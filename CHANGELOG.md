# Changelog

All notable changes to Faststrap will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.11.1] - 2026-12-18

### Added

- **Faststrap Motion v2 (GSAP 3.15.1 integration)**:
  - External CSP-safe browser runtime (`src/faststrap/static/js/faststrap-gsap.js`) exposing `window.FaststrapGsap` (`init`, `destroy`, `refresh`, `register`, `get`, `flipCapture`) with `gsap.context()`, `gsap.matchMedia()`, HTMX 2/4 + OOB + history snapshot cleanup, batched `ScrollTrigger.refresh()`, and bounded anti-flash failsafe.
  - First-class timelines & composition: `GsapTimeline`, `Step`, `Label`, `NestedTimeline`, `Gsap.control_attrs()`, `Gsap.effect()`, `Gsap.custom_ease()`, generic `vars`/`to_vars`/`keyframes`/`method`/`mobile` support.
  - Scroll capabilities: `Scroll`, `Gsap.on_scroll()`, `Gsap.scroll_batch()`, `Gsap.scroll_to()`, `Gsap.scroll_smoother()`.
  - Text & SVG capabilities: `Gsap.split_attrs()` (`autoSplit`/`onSplit`), `Gsap.scramble_text()`, `Gsap.type_text()`, `Gsap.draw_svg()`, `Gsap.morph_svg()`, `Gsap.motion_path()`.
  - Interaction & layout capabilities: `Gsap.flip()`, `Gsap.draggable()` (with Arrow-key fallback), `Gsap.observer()`, `Gsap.magnetic()` (`quickTo()`).
  - Selective plugin loading (`plugins=...`) and self-hosting (`asset_base=...`) on `add_gsap()` / `gsap_assets()`, with warn-and-merge on repeated `add_gsap()` calls.
  - 14 runnable practical demonstrations in `examples/motion_demos/` (`DEMO-01`..`DEMO-14`), a curated gallery, and three visually distinct flagship apps (product story, operations dashboard, and timeline lab).
  - Required Playwright browser CI job in `.github/workflows/test.yml`; local remediation and release caveats are tracked in `faststrap_motion_engineering_bundle/`.

### Fixed

- Hardened GSAP runtime lifecycle handling: ScrollTrigger and paused-timeline content no longer gets exposed by the generic visibility timer before activation; failed custom effects remain isolated from valid neighboring declarations.
- Made repeated `add_gsap()` calls preserve plugin-before-runtime script order and allow a later call to add the runtime once.
- Preserved active animations during HTMX history snapshots, honored declined and non-replacing swaps during teardown, and covered the selected HTMX 2/4 history and swap paths in browser tests.
- Corrected responsive animation ownership and named instance cleanup for deferred tweens, SplitText, QuickSetter, and interactive handlers. SplitText cleanup now removes only the accessible label Faststrap added.
- Added ScrollTrigger support to `Gsap.type_text(scroll=Scroll(...))` and clarified plugin loading and progressive-enhancement behavior in the docs.
- Corrected the `scroll_batch` example so child elements do not also declare competing load animations.
- Verified wheel and source archive runtime inclusion and clean target installation; expanded the audit and release verification records.

## [0.10.3] - 2026-12-13

### Added

- **Data / ML & Server-Side `DataTable` Ergonomics**: Added `DataTableState` (`from_params`, `from_request`, `to_query_params`), `DataTable.from_request()`, `DataTable.from_query()` / `datatable_from_query()`, `ConfusionMatrix`, and `LogViewer`.
- **M2 Offline PWA Primitives**: Added `OfflineBanner` (auto-toggling via `navigator.onLine` + `online`/`offline` events), `SyncQueueBadge`, `SyncStatusIndicator`, and `PendingChangesList`.
- **AI / Agent UI Primitives**: Added `ThreadMessage`, `MessageThread`, `ToolCallCard`, `AgentTrace`, `ReasoningTimeline`, and `EvalResultCard`.
- **App-Shell, Document & Workflow Helpers**: Added `Sidebar`, `PdfViewer` (`PdfEmbed`), `ResourceList`, `CopyButton`, `DiffViewer`, and `BulkActionBar`.
- **Mobile Refinements**: Added `MobileFilterSheet`, `TouchTarget`, and `ResponsiveVisibility`.
- **Zero-Dependency Agent Protocol (`faststrap.agents`)**: Added `@agent_action`, `AgentManifest`, `build_agent_manifest()`, `mount_agent_manifest()` (`/.well-known/faststrap-agent.json`), `export_form_schema()`, and `export_table_schema()`.
- **ModernToast Opt-In Enhancements**: Added `dedupe_key`, `show_progress`, and `toast_response(..., modern=True)` for server-rendered `ModernToast` OOB swaps.

### Fixed

- `DataTableState.from_request()`: Prioritized `request.query_params` over `isinstance(request, Mapping)` so Starlette `Request` objects (which inherit from `Mapping`) parse query parameters instead of ASGI `scope`.
- `Theme`: Added missing Bootstrap 5.3 dark-mode CSS variables (`--bs-secondary-color`, `--bs-tertiary-bg-rgb`, etc.) to `_DARK_MODE_VARS` so `mode="auto"` maintains contrast in dark mode.
- `add_pwa()`: Fixed the `/offline` fallback route to stack vertically (`flex-column`), render `Icon("wifi-off")`, and render a primary `Retry` link button.
- `Toast` & `SimpleToast`: Differentiated `role="status"` / `aria-live="polite"` vs `"alert"` / `"assertive"` by variant, added `dismissible: bool = True` for title-less `Toast`s, merged custom `style` on `SimpleToast`, added `prefers-reduced-motion` guard for `toastFadeOut`, cleaned up dismissed `.toast` nodes on `hidden.bs.toast`, and hooked `htmx:oobAfterSwap` in `faststrap-init.js`.
- `ModernToast` & `ModernToastStack`: Fixed `gap-8` → `gap-2` and centering `--fs-toast-offset`, `stackQueues` cleanup on early dismiss/`dismissAll`, `focusout` `relatedTarget` check, `remaining <= 0` timer expiry, reduced-motion immediate removal, Pointer Events + axis-locked swipe with cancel reset, and `htmx:oobAfterSwap` initialization.
- **Docs & Discovery Sync**: Wired 6 new component/guide pages into `mkdocs.yml`, updated component counts to `203` in `README.md` and `docs/components/index.md`, and regenerated `docs/llms.txt` and `docs/llms-full.txt`.

## [0.10.2] - 2026-12-01

### Added

- Added AST-based component signature and common-pitfall checks (`Col(cols=...)`, `Row(g=...)`, `Stack(vertical=...)`, `FormGroup("label", Input(...))`, `add_bootstrap()` inside handlers) to `faststrap doctor` (`--strict` / default diagnostics).
- Registered `AuthLayout`, `DashboardLayout`, and `LandingLayout` in the component registry for complete `list_components()` / `list_component_metadata()` discovery.
- Added comprehensive tests for `static_export.py`, `AuthLayout`, `DashboardLayout`, `LandingLayout`, `FormBuilder.from_pydantic()`, `faststrap doctor`, and optional Playwright browser/axe-core smoke checks (`tests/browser/`).

### Changed

- Graduated proven core primitives (`Stack`, `Cluster`, `Center`, `PageHeader`, `SectionHeader`, `KeyValueList`, `RecordDetail`, `CodeBlock`, `JsonViewer`, `FormSection`, `DashboardLayout`, `LandingLayout`) from `@beta` to `@stable`.
- Updated `tests/test_htmx4_compat.py` to test `FastHTML(htmx4=False)` and `FastHTML(htmx4=True)` explicitly across FastHTML releases.

### Fixed

- `StickyActionBar(safe_area=True)`: replaced `py-2` with `pt-2` so Bootstrap's `.py-2 !important` no longer overrides `.faststrap-sticky-action-bar-safe` bottom safe-area inset padding.
- `MobileToolbar` & `MobileAppShell`: added `.faststrap-mobile-toolbar-light` CSS surface rules, `z-2` layering for `sticky=True`, and sticky-slot propagation in `MobileAppShell._slot()`.
- `SegmentedControl`: used `btn-group-vertical` for `orientation="vertical"` and omitted `data-fs-input-id` when `hidden_input=False`.
- `Snackbar`: removed `btn-close-white` from Bootstrap `.alert-*` surfaces for contrast across light/pastel variants and added non-`env()` `1rem` fallbacks for top/bottom placements.
- `Chip` & `Tag`: added `border: 1px solid transparent` and `:focus-visible` styles on interactive chips, restricted `cursor: pointer` to interactive chips, added `prefers-reduced-motion` transition guard, rejected `href` + button `type` conflicts, fixed `btn-close` contrast on `light`/`warning`/`info` tags, and expanded `_parse_htmx_attrs` for double quotes and hyphenated `hx-*` attributes.
- `DataTable`: added `role="list"` to `.faststrap-data-table-stack` for `ListItem` rows, added padding to custom `mobile_card_renderer` cards, added `aria-label` to `searchable=True` inputs, and added `hx-include="closest form"` on endpoint-driven search inputs.
- `ListItem`: added standard `line-clamp` and `overflow-wrap: anywhere` to 2- and 3-line clamped titles.

## [0.10.1] - 2026-10-20

### Added

- Added optional mobile sorting controls to `DataTable` card/stack views. They preserve
  search and filters, reset pagination, and use the configured endpoint/base URL and
  HTMX target.
- Added configurable `breakpoint` and `content_id` options to `MobileAppShell`; desktop
  sidebars now sit beside the main content region.
- Added viewport positioning and safe-area-aware offsets for top/bottom `Snackbar`
  placements.
- v0.10.0 Mobile Wave foundations: `MobileAppShell`, `SafeArea`, `MobileToolbar`,
  `StickyActionBar`, `SegmentedControl`, `Chip`, `ChipGroup`, and `Snackbar`.
- Responsive mobile composition built from existing Faststrap navigation, layout,
  button, and HTMX-friendly primitives without a required custom JavaScript layer.
- Responsive Collections: `ListItem`, `ListView`, `GridList`, `CollectionView`,
  and `ViewToggle` for accessible list/grid browsing, including record renderers,
  explicit empty/loading states, and active/loading list-row states.
- `DataTable` mobile `cards` and `stack` presentations, per-field renderers,
  per-record custom mobile renderers with HTMX-capable action content, and an
  explicit `mobile_mode=None` opt-out.

### Changed

- Made HTMX-action `Chip` instances native keyboard-operable buttons and rejected
  incompatible removable-chip action combinations.
- Added safe-area fallback padding to `BottomNav` while preserving explicit user styles.
- Improved the responsive collections example's mobile filter layout and refreshed
  component/API documentation and generated LLM references.

### Fixed

- Fixed `ChipGroup` selection processing by defining and updating each chip's attributes
  inside its loop, preventing a runtime `NameError`.
- Fixed desktop sidebar composition in `MobileAppShell`, responsive collection filter
  sizing, and missing `Snackbar` top/bottom placement behavior.

## [0.9.1] - 2026-10-18

### Added

- FastHTML 0.14.x platform shift and HTMX 4.0.0 dual-engine compatibility support.
- `FaststrapHtmx` cross-version JavaScript bridge (`faststrap-htmx.js`) normalizing lifecycle events (`onSwap`), element processing (`process`), and version detection (`isV4`) across HTMX 2.x and 4.x.
- HTMX 4 opt-in and security configuration options in `add_bootstrap()`: `htmx4` (with auto-detection from FastHTML app), `htmx_compat` (loads official `hx-compat` 2.x extension), `allow_extensions` (extension allow-list policy), and `hx_config` (custom `<meta name="htmx-config">` injection).
- `multi_response` preset (`@beta`) in `faststrap.presets` enabling atomic returns of primary content, arbitrary out-of-band swapped elements (`hx_swap_oob`), and optional toast notifications.
- `DataTable(poll_morph=True)` parameter supporting DOM morphing swaps (`hx-swap="morph"`) during periodic polling without losing input focus, expanded details, or scroll position.
- `SSETarget(engine="eventsource" | "htmx")` allowing developers to explicitly toggle between native browser EventSource or HTMX SSE extensions.
- `LoadingButton(pending=...)` parameter supporting optimistic pending UI states via HTMX 4 `hx-pending`.

- Shared visual tokens in `faststrap.core.visual` (`radius_class`/`shadow_class`)
  mapping `none|sm|md|lg|pill` radius and `none|sm|md|lg` shadow tokens to
  Bootstrap utilities.
- `Toast`: `radius`, `header_cls`, `body_cls`, and `close_button_cls` hooks;
  `SimpleToast`: `radius` and `body_cls`; `ToastContainer(container_id=None)`
  auto-generates a unique id so multiple containers can coexist.
- `ModernToast`: `radius`, `shadow`, `title_cls`, `message_cls`, and
  `close_button_cls`; participates in `set_component_defaults("ModernToast", ...)`
  for `intent`/`duration`. The declared `minimal` visual style now ships CSS.
  `ToastPlacement` (and the modern-toast family) is now exported from the
  top-level package.
- `FloatingActionButton`: logical `size` (`sm`=44px, `md`=48px, `lg`=56px via
  `--fs-fab-size`), `offset` (viewport inset rem units via `--fs-fab-inset`),
  and `shape="pill"` for extended icon+label FABs. Sizing/inset tokens are now
  CSS variables; the default render is now the balanced 48px medium circle.
  `position`,
  `size`, and `shape` are validated and raise `ValueError` for unknown values.
- `GradientButton`: `text_color` override and `hover` treatment
  (`lift`/`glow`/`none`); the `blue` and `green` presets were darkened
  alongside `orange`/`pink` so every preset keeps ≥3:1 contrast (WCAG
  non-text/UI) against the default white label, and `hover="none"` now fully
  disables hover/focus treatment.
- `ProfileDropdown`: flexible trigger API — `layout` (`horizontal` keeps the
  subtitle on one line instead of stacking), `avatar_size`,
  `trigger_cls`, `menu_cls`, `item_cls`, menu `footer` slot, and optional
  3-tuple items merging extra attributes onto anchors. The toggle is now a
  native `<button>` with an `aria-label` so the menu opens via click, `Enter`,
  or `Space`. Participates in global component defaults.
- `CalendarDatePicker`: `apply_cls` / `clear_cls` button class hooks.
- `ResultCard`: `icon_cls`, `title_cls`, `message_cls` slots.
- `Sheet`: `radius` token (`lg` default preserves `rounded-top-4`).
- `ErrorDialog`: `icon_cls` and `message_cls` hooks.

### Changed

- Updated core dependency requirement in `pyproject.toml` to `python-fasthtml>=0.14.13`.
- Migrated internal swap listeners across `faststrap-init.js`, `modern-toast.js`, `ChartJS`, `GSAP`, and `SplitPane` from raw `htmx:afterSwap` event binding to the unified `FaststrapHtmx.onSwap` bridge.

- Extracted Faststrap's browser initialization script from inline Python source into
  `src/faststrap/static/js/faststrap-init.js`, allowing the initializer to be served
  as a cacheable static asset in both local and CDN modes.
- Updated roadmap and contributor documentation to reflect the v0.9.0 baseline,
  Milestone M0 cleanup completion, and the next mobile/offline/ML roadmap sequence.
- Expanded the upgrade guide with a v0.5.x to v0.9.x migration path and clarified
  optional `faststrap[markdown]` installation guidance.

### Fixed

- Fixed `SimpleToast` animation timing so the visible duration matches the `duration`
  parameter instead of lasting twice as long.
- Fixed native `Toast` component by adding Bootstrap Toast initialization to
  `faststrap-init.js`, so `data-bs-autohide`, `data-bs-delay`, and dismiss controls
  now work as expected.
- Fixed `ModernToast` to use `data-fs-dismiss` instead of inline `onclick`, and
  centralized dismiss behavior in a new `modern-toast.js` runtime.
- Fixed `ModernToast` so `intent="error"` and `intent="loading"` render valid
  Bootstrap color classes (`border-danger`/`text-danger` and
  `border-primary`/`text-primary`), repairing both direct usage and the legacy
  `variant="danger"` deprecation path.
- Wired the previously-decorative `ModernToast.animation` and
  `ModernToastStack.max_visible` parameters: distinct `fade`/`zoom`/`none`
  motions now ship CSS, and `max_visible` queueing is implemented in
  `modern-toast.js` (excess toasts are hidden until open ones dismiss).
- Fixed `ToastAction`/`cancel` style resolution so typed style names
  (`primary`/`secondary`/`destructive`/`outline`) map to valid `btn-*` classes.
- Made `ProfileDropdown`'s trigger a native `<button>` with an `aria-label`, so
  the menu is keyboard-operable and screen-reader announced.

### Added

- `Separator` — semantic divider component with horizontal/vertical orientation,
  optional label, and configurable thickness/spacing.
- `Kbd` — styled keyboard key indicator for documenting shortcuts and hotkeys.
- `OTPInput` — CSS-only single-field OTP input (zero-JS) using `maxlength`,
  `inputmode="numeric"`, and CSS letter-spacing for visual digit separation.
- `OTPInputGroup` — multi-field OTP input with auto-advance between digit boxes.
  Uses 1 line of JavaScript via Faststrap INIT_SCRIPT for focus management.
- `AspectRatio` — responsive aspect ratio container using CSS `aspect-ratio`.
- `Tag` — interactive tag/chip component with optional remove button and icon support.
  Distinct from `Badge` (which is purely informational).
- `ModernToast` JS runtime with auto-dismiss, keyboard dismiss, pause-on-hover,
  swipe-to-dismiss, and centralized dismiss handling.
- Modernized `ModernToast` types with `ToastIntent`, `ToastPlacement`, `ToastAction`,
  `ToastAnimation`, and `ToastCloseReason`, while preserving backward compatibility
  for `variant`, `position`, and `style` via deprecation warnings.

## [0.8.1] - 2026-07-15

### Fixed

- Fixed the deprecated Faststrap `Form` compatibility alias so `from faststrap import *`
  no longer breaks ordinary FastHTML `Form(...)` usage in examples or user apps.
- Fixed `SimpleToast` animation: added `pointer-events: none` and `visibility: hidden` at
  animation end so toasts become non-interactive after auto-hide completes.
- Removed non-functional close button from `SimpleToast` (no-JS component cannot handle
  click events without JavaScript). The `Toast` component (requires JS) still has a
  working close button.
- Removed `alert-dismissible` class from `SimpleToast` since there is no dismiss handler.
- Fixed `ModernToastStack` hardcoded `z-index: 1080` — now uses
  `z-index: var(--fs-toast-z-index, 1080)` for theme customizability.

### Added

- `Separator` — semantic divider component with horizontal/vertical orientation,
  optional label, and configurable thickness/spacing.
- `Kbd` — styled keyboard key indicator for documenting shortcuts and hotkeys.
- `OTPInput` — CSS-only single-field OTP input (zero-JS) using `maxlength`,
  `inputmode="numeric"`, and CSS letter-spacing for visual digit separation.
- `OTPInputGroup` — multi-field OTP input with auto-advance between digit boxes.
  Uses 1 line of JavaScript via Faststrap INIT_SCRIPT for focus management.
- `AspectRatio` — responsive aspect ratio container using CSS `aspect-ratio`.
- `Tag` — interactive tag/chip component with optional remove button and icon support.
  Distinct from `Badge` (which is purely informational).

## [0.8.0] - 2026-05-16

### Added

- Added the planned v0.8.0 zero-dependency core primitive wave:
  - `Stack`, `Cluster`, and `Center` for common layout composition.
  - `PageHeader` for dashboard/product page headings with actions.
  - `KeyValueList`, `RecordDetail`, `CodeBlock`, and `JsonViewer` for data/dev-app display.
  - `FormSection` for grouped form sections.
  - `PollUntil` for HTMX polling until final replacement markup is returned.
- Absorbed the safe, dependency-free visual primitives from the private community scratchpad into core:
  - `FlipCard`, `TiltCard`, `RevealCard`, and `GlowCard`
  - `DotsLoader`, `RingLoader`, `WaveLoader`, `PulseLoader`, `PolygonLoader`, `TypewriterLoader`, `ShadowLoader`, and `ProgressRing`
  - `GradientButton`, `FloatingActionButton`, and `ParallaxSection`
- Added `faststrap-visual.css` and wired it into local/CDN assets and PWA precache defaults.

### Fixed

- Fixed `ModernToast` dismiss controls so the close button renders a single icon and removes the toast reliably.
- Fixed `examples/05_new_components/v070_workflow_patterns.py` by avoiding a nested `Style(Style(...))` wrapper that caused FastHTML serialization errors.
- Fixed mkdocstrings rendering for Google-style examples by changing source docstring headings from `Example:` to `Examples:`.

### Documentation

- Corrected high-impact docs inaccuracies for `Hero`, `Button` outline variants, `InfiniteScroll` thresholds, SEO `url` versus `canonical`, modal accessibility parameters, and preset API tables.
- Removed the internal proposed components planning page from the public MkDocs navigation.
- Added docs pages for the component registry, component defaults / `UNSET`, `theme_variant_css()`, custom component authoring, live validation, KPI/metric/trend cards, feature grids, pricing patterns, and `NavbarModern`.
- Expanded docs for `GlassNavbar`, `SidebarNavbar`, `FormBuilder.from_pydantic()`, `Avatar`, `ModernToast`, `Chart`, `MapView`, and `Carousel`.
- Expanded docs for advanced form controls, notification/install surfaces, `Sheet`, `Markdown`, `Mermaid`, `Svg`, and `TextClamp`.
- Added a component index, architecture/render-model guide, performance guide, upgrade guide, and moved internal planning docs out of the public docs tree.
- Polished README/showcase presentation and added documentation standards for future component pages.
- Updated the roadmap with the next core primitive wave, optional integration priority order, AI/agent surface scope, and playground adoption track.

## [0.7.0] - 2026-05-07

### Added

- Completed the planned v0.7.0 component wave:
  - `ResultCard`
  - `Avatar` and `AvatarGroup`
  - `StatusBadge` and `BadgeGroup`
  - `InlineEditor`
  - `Timeline` and `TimelineItem`
  - `Stepper` and `StepperStep`
  - `CalendarDatePicker`
  - `FormWizard` and `WizardStep`
  - `CommandPalette` and `CommandItem`
- Added optional integrations:
  - `ModernToast` and `ModernToastStack`
  - `ChartJS`, `add_chartjs()`, and `chartjs_assets()` for `faststrap[chartjs]` workflows
  - GSAP motion helpers: `Gsap`, `GsapReveal`, `Motion`, `add_gsap()`, and `gsap_assets()` for `faststrap[gsap]` workflows
- Added framework ergonomics and pattern helpers:
  - `ConfirmAction` for HTMX-friendly destructive action confirmation
  - `LiveValidationField` and `ValidationMessage` for live field validation flows
  - `DataTable.query_params()` and `DataTable.page_url()`
  - `Pagination` query preservation, custom page parameter support, and HTMX link support
  - `theme_variant_css()` for light/dark CSS variant generation
  - registry discovery helpers: `find_components()`, `get_components_by_pattern()`, and `list_component_metadata()`
- Added focused examples for the v0.7.0 component wave:
  - `examples/05_new_components/v070_component_wave.py`
  - `examples/05_new_components/v070_workflow_patterns.py`
  - `examples/05_new_components/v070_optional_integrations.py`
- Added v0.7.0 showcase references:
  - `showcase/atlas_command_center.py`
  - `showcase/onboardflow_workspace.py`

### Changed

- Updated README component inventory to 128 registered UI components and 145+ total components/helpers/presets.
- Updated examples, showcase docs, and roadmap references for the completed v0.7.0 scope.
- Refined `StatCard` with `delta` / `delta_type` aliases, default resolution, and the `faststrap-stat-card` theme hook.

### Fixed

- Added pre-release audit hardening for default resolution, PWA script escaping, asset setup idempotency, registry discovery locking, and large `DataTable` pagination.
- `resolve_defaults()` now distinguishes omitted values from explicit `None`, allowing a component call to clear a global default safely.
- `PwaMeta()` and `add_pwa()` now share the same default icon path.
- Repeated `add_bootstrap()` calls now warn and return instead of raising after a successful setup.
- Large `DataTable` paginators now render a bounded page window with ellipses instead of every page link.
- `Button()` now defaults rendered `<button>` elements to `type="button"` to avoid accidental form submission.
- `Navbar()` collapse targets remain unique even when multiple navbars reuse the same root `id`.
- Hardened `require_auth()` redirects to preserve only relative return paths and avoid open redirect behavior.
- Corrected `InfiniteScroll` threshold handling for valid HTMX behavior while preserving existing length-based threshold usage through Faststrap runtime support.
- Fixed `DataTable` local search/sort state, pagination index slicing, and `aria-sort` output.
- Fixed `ExportButton` handling of repeated query params and POST hidden inputs for multi-value filters.
- Fixed `DateRangePicker` preset behavior so documented presets perform real state updates.
- Fixed textarea rendering in `Input()` so generated HTML is valid.
- Fixed SSE target replacement handling across repeated `outer` and `replace` swaps.
- Fixed modal/drawer focus trapping so hidden overlays do not steal focus on initial page load.
- `PageMeta()` now omits empty canonical tags.
- `SEO()` now emits `og:type` only when Open Graph content is present.
- `StructuredData.local_business()` now normalizes common weekday ranges into valid Schema.org values.

### Documentation

- Corrected docs and examples for `Input`, `DataTable`, `DateRangePicker`, `SSETarget`, `InfiniteScroll`, `require_auth`, and SEO helpers so the published contract matches shipped behavior.
- Promoted mature components to stable where the public API is now considered safe to depend on:
  - `EmptyState`
  - `Figure`
  - `Hero`
  - `StatCard`

### Quality

- Added regression coverage for auth redirects, infinite scroll thresholds, SEO metadata, structured data normalization, stable markers, and the v0.6.0 patch fixes.
- Release gate target for v0.7.0:
  - `black --check src/faststrap tests`
  - `ruff check src/faststrap tests`
  - `mypy src/faststrap --exclude 'src/faststrap/templates/.*'`
  - `pytest -q` (779 collected tests)
  - `mkdocs build -q`

## [0.6.0] - 2026-03-17

### Added

- Data foundations:
  - `DataTable` with sorting, search, pagination, and export query helper
  - `Chart` wrapper for Matplotlib, Plotly, Altair, and raw SVG/HTML
  - Metric cards: `MetricCard`, `TrendCard`, `KPICard`
  - `DashboardGrid` responsive dashboard layout
- Filter inputs:
  - `FilterBar`, `DateRangePicker`, `MultiSelect`, `RangeSlider`, `ExportButton`
- Realtime:
  - `SSEStream` preset and `SSETarget` component
- Notification UI:
  - `NotificationCenter` dropdown hub
- Renderers:
  - `Svg` (sanitized SVG renderer)
  - `Mermaid` (Mermaid diagram renderer with auto-init)
- `FormErrorSummary` helper for aggregated form errors.

### Changed

- Docs coverage expanded across new v0.6.0 components, with previews and security notes.
- README and ROADMAP updated to reflect v0.6.0 delivery and counts.
- Mermaid diagrams auto-initialize on page load and after HTMX swaps when Mermaid.js is present.

### Fixed

- Mojibake/encoding artifacts in docs and presets header text.

### Quality

- Added tests for `Svg` and `Mermaid`.
- Full gate pass:
  - `black src/faststrap tests`
  - `ruff check src/faststrap tests`
  - `mypy src/faststrap`
  - `pytest -q` (683 passed)

## [0.5.9] - 2026-03-07

### Added

- `MapView` experimental display component for embedding lightweight map views.
- `Markdown` display component with optional renderer and sanitization strategy.
- `Form.from_pydantic()` beta helper for generating forms from Pydantic models.
- `Table.from_df()` beta helper for static table generation from pandas/polars dataframes.
- Preset expansions:
  - `OptimisticAction`
  - `LocationAction`
- PWA advanced foundations:
  - background sync scaffolding
  - push scaffolding
  - route-aware cache policy controls

### Changed

- Extended deployment documentation and navigation coverage (including Render).
- Release docs (`README.md`, `ROADMAP.md`) aligned to current pre-v0.6 delivery state.
- `SearchableSelect` now supports `csp_safe=True` to avoid per-option inline click handlers.

### Fixed

- `MapView` coordinate and zoom input validation now fails fast with clear `ValueError`s.
- `Table.from_df()` now validates:
  - non-negative `max_rows`
  - requested dataframe columns exist
- `Form.from_pydantic()` optional type detection improved for `X | None` unions.
- `Form.from_pydantic()` now maps field descriptions to `FormGroup` help text.
- Deterministic auto-ID generation for interactive components (`Accordion`, `Carousel`, `Modal`, `SearchableSelect`) to reduce HTMX fragment ID drift.
- `GlassNavbar` now preserves string `style` values.
- CDN fallback now correctly uses `@main` reference instead of `@vmain` in editable/dev mode.
- `add_bootstrap()` duplicate-call guard now only marks success after setup completes.
- `Sheet` now merges height behavior for both dict and string `style` values.
- `convert_attrs()` now normalizes complex `css_vars`/`data`/`aria` values and preserves boolean false as `"false"` for structured attributes.

### Quality

- Added/updated focused tests for:
  - map input validation
  - dataframe bridge validation paths
  - pydantic description/help-text mapping
  - deterministic ID behavior
  - `attrs.convert_attrs` edge cases
  - `BottomNav`/`Sheet` coverage
  - `SearchableSelect` CSP-safe rendering path
- Full gate pass:
  - `ruff check .`
  - `black --check .`
  - `mypy .`
  - `pytest -q` (646 passed)

## [0.5.8] - 2026-03-06

### Fixed

- `use_cdn=True` now covers all Faststrap static assets. Faststrap effects CSS,
  layouts CSS, and favicon are now served from jsDelivr GitHub CDN (version-pinned).
  No local `StaticFiles` are mounted when `use_cdn=True`.
- Bootstrap Icons CDN link now supports optional SRI wiring if upstream publishes
  an official hash for the pinned version.

### Added

- Duplicate `add_bootstrap()` call guard with clear error messaging.
- `components` parameter on `add_bootstrap()` for conditional Bootstrap JS injection.
- `FASTSTRAP_CDN_CSS_FILES` manifest list for easy future CDN asset expansion.
- Deployment docs: Vercel, Railway, Render, Fly.io, VPS, and split architecture.
- `faststrap doctor` extended with:
  - FastHTML version compatibility check
  - `add_bootstrap()` presence check
  - serverless CDN detection
  - `serve()` usage detection in serverless environments

### Infrastructure

- jsDelivr GitHub CDN integration for Faststrap-specific static assets with
  package-version pinning.

## [0.5.6.post3] - 2026-02-23

### Fixed

- Fixed `add_pwa()` `/sw.js` route response handling to avoid FastHTML response double-wrapping.

### Changed

- Upgraded built-in service worker to a production-safe baseline:
  - tolerant pre-cache installation (`Promise.allSettled`)
  - runtime cache writes for successful GET responses
  - network-first navigation with offline fallback
  - stale-while-revalidate for static assets
- Added `add_pwa()` cache configuration knobs:
  - `cache_name`
  - `cache_version`
  - `pre_cache_urls`
- Added PWA regression tests that perform real HTTP requests for `/manifest.json` and `/sw.js`.
- Updated `docs/PWA_GUIDE.md` with current PWA capabilities, strategy details, and customization guidance.
- Updated `README.md`, `ROADMAP.md`, and `ROADMAP_EXPANDED.md` to document:
  - stable default `add_pwa()` behavior
  - advanced PWA features as explicit opt-in roadmap work

### Quality

- Re-ran formatting, linting, type checks, and full test suite before tagging.

## [0.5.6.post2] - 2026-02-21

### Changed

- Untracked generated coverage artifact (`coverage.xml`) from the repository root.
- Added CI guardrails to fail builds when generated/debug artifact files are tracked in commits.
- Bumped package version marker to `0.5.6.post2` for this maintenance patch.
- Added release-process tracking sections:
  - contributor release checklist
  - roadmap implementation-tracking notes for agreed follow-ups
- Refreshed docs/roadmap status metadata to reduce version/metrics drift.

### Quality

- Re-ran formatting, linting, type checks, and full test suite before tagging.

## [0.5.6.post1] - 2026-02-20

### Changed

- Harmonized release documentation between `README.md` and `ROADMAP.md` to reflect what is already shipped vs deferred after v0.6.
- Added explicit suggested release-cut sequence:
  - `v0.5.6`: accessibility + toggle group + text clamp + notification presets
  - `v0.5.7`: PageMeta + form error mapper
  - `v0.5.8`: doctor CLI + docs/version/changelog consistency cleanup
  - `v0.6.0`: broader milestone after markdown/location decisions
- Updated roadmap status labels to align with the current pre-v0.6 planning view.

### Quality

- Re-ran formatting, linting, type checks, and full test suite before finalizing this patch release.

## [0.5.6] - 2026-02-20

### Added

- **Accessibility module (`faststrap.accessibility`)**:
  - `SkipLink`
  - `VisuallyHidden`
  - `LiveRegion`
  - `FocusTrap`
- **Single-active group component**:
  - `ToggleGroup` for sort/tab/filter style button groups
- **Long text utility component**:
  - `TextClamp` with optional expandable/collapsible button
- **Notification presets** on top of existing feedback components:
  - `NoticeToast`, `NoticeAlert`
  - `SuccessToast`, `ErrorToast`, `WarningToast`, `InfoToast`
- **Head/meta composer**:
  - `PageMeta` for SEO + canonical + optional PWA/favicon composition with dedupe
- **Form validation bridge**:
  - `extract_field_error`, `map_formgroup_validation`, `FormGroupFromErrors`
- **CLI support**:
  - `faststrap` entrypoint
  - `faststrap doctor` diagnostics command

### Documentation

- Added docs for accessibility helpers, doctor CLI, ToggleGroup, TextClamp, notification presets, and PageMeta.
- Added feature demo app: `examples/05_new_components/pre_v060_features.py`.

### Quality

- Added focused tests for all new modules and integrations.

## [0.5.4] - 2026-02-11

### Added

**New Module: `faststrap.presets`** - HTMX interaction patterns and server-side response helpers

- **Interaction Presets** (5 components):
  - `ActiveSearch` - Live search with debounced server requests
  - `InfiniteScroll` - Infinite feed loading on scroll
  - `AutoRefresh` - Auto-polling for live updates
  - `LazyLoad` - Lazy-loaded content blocks
  - `LoadingButton` - Button with automatic loading state
- **Response Helpers** (6 functions):
  - `hx_redirect()` - Client-side redirect via HX-Redirect header
  - `hx_refresh()` - Full page refresh
  - `hx_trigger()` - Trigger client-side events
  - `hx_reswap()` - Change swap strategy dynamically
  - `hx_retarget()` - Change target element dynamically
  - `toast_response()` - Return content + out-of-band toast
- **Auth Decorator**:
  - `@require_auth` - Session-based route protection

**Error Handling Components** (2 components):

- `ErrorPage` - Full-page error displays for 404, 500, 403, and custom errors
  - Returns `(Title, Div)` tuple for FastHTML routes
  - Supports backend error messages
  - Customizable titles, icons, and action buttons
- `ErrorDialog` - Modal error displays with retry actions
  - HTMX out-of-band swap support
  - Backend error message integration
  - Variant support (danger, warning, info)

**Form Enhancements** (3 components):

- `FormGroup` - Wraps inputs with labels, help text, and validation feedback
  - Automatic validation state handling
  - Required field indicators
  - Error and success message display
- `ThemeToggle` - Dark/light mode toggle with HTMX server-side persistence
  - Bootstrap switch styling with icon indicators
  - Session/cookie/database persistence support
  - Optional label display
- `SearchableSelect` - Server-side searchable dropdown using HTMX
  - Replaces Select2/Choices.js with pure HTMX
  - Debounced search
  - Initial options support

**Pattern Components** (3 components):

- `FooterModern` - Multi-column footer with branding, links, social icons
  - Responsive grid layout
  - Customizable background and text variants
  - Dynamic link generation support
- `Testimonial` - Customer testimonial card with avatar and rating
  - Star rating display
  - Avatar image support
  - Role/title display
- `TestimonialSection` - Testimonial grid section with title
  - Configurable column count
  - Section title and subtitle
  - Responsive layout

**Layout Components** (1 component):

- `AuthLayout` - Centered authentication page layout
  - Branding and logo support
  - Form field integration
  - Footer links for navigation
  - HTMX compatible

### Changed

- **Restructured `components/patterns/`** - Converted from single file to package directory
  - Extracted `FooterModern` to `patterns/footer.py`
  - Extracted `Testimonial` and `TestimonialSection` to `patterns/testimonial.py`
  - Extracted `NavbarModern` to `patterns/navbar.py`
  - Extracted `Feature` and `FeatureGrid` to `patterns/feature.py`
  - Extracted `PricingTier` and `PricingGroup` to `patterns/pricing.py`
  - Fixed Korean docstring issue in patterns module

### Documentation

- **Added comprehensive component documentation** (8 new docs):
  - `docs/components/feedback/error-page.md` - ErrorPage usage guide
  - `docs/components/feedback/error-dialog.md` - ErrorDialog usage guide
  - `docs/components/forms/formgroup.md` - FormGroup usage guide
  - `docs/components/forms/theme-toggle.md` - ThemeToggle usage guide
  - `docs/components/forms/searchable-select.md` - SearchableSelect usage guide
  - `docs/components/patterns/footer-modern.md` - FooterModern usage guide
  - `docs/components/patterns/testimonial-section.md` - TestimonialSection usage guide
  - `docs/layouts/auth.md` - AuthLayout usage guide
  - `docs/api/presets.md` - Presets module API reference
  - `docs/api/seo.md` - SEO module API reference
  - `docs/components/seo/meta.md` - SEO Meta usage guide
  - `docs/components/seo/structured-data.md` - SEO StructuredData usage guide
- All documentation includes live previews, use cases, integration patterns, and best practices

### Testing

- **Added 107 new tests** for v0.5.4 components
  - 23 tests for SEO Meta component
  - 15 tests for SEO StructuredData helper
  - 15 tests for ErrorPage
  - 11 tests for ErrorDialog
  - 10 tests for FormGroup
  - 10 tests for ThemeToggle
  - 9 tests for SearchableSelect
  - 14 tests for pattern components
- All 426 existing tests continue to pass

### Summary

**Component Count:** 51 → 67 (+16 components)  
**Module Count:** 5 → 7 (+2 modules: `presets`, `seo`)  
**Release Theme:** "SEO, Interaction Presets & Error Handling"

This release dramatically improves the developer experience with ready-to-use SEO tools, HTMX patterns, comprehensive error handling, and essential form enhancements. The new `faststrap.seo` and `faststrap.presets` modules are killer features that eliminate boilerplate for common web tasks.

---

## [0.5.3] - 2026-01-18

### Fixed

- **Bug #1**: Eliminated duplicate component defaults code in `core/theme.py`
  - Extracted defaults to `_DEFAULT_COMPONENT_DEFAULTS` constant
  - Reduced code duplication by 30 lines
  - Improved maintainability and consistency
- **Bug #2**: Fixed non-deterministic navbar IDs in `components/navigation/navbar.py`
  - Replaced `random.randint()` with deterministic counter
  - Enables consistent HTML output for snapshot testing
  - Better debugging experience
- **Bug #3**: Fixed Google Fonts URL encoding in `core/assets.py`
  - Now uses `urllib.parse.quote()` for proper URL encoding
  - Handles font names with spaces and special characters correctly
  - Standards-compliant font loading
- **Bug #4**: Improved registry autodiscovery error handling in `core/registry.py`
  - Safe attribute access using `getattr()` with fallback
  - Better error messages for malformed modules
  - More robust component discovery

### Documentation

- **Added**: Comprehensive docstring for `BaseComponent` class
  - Explains purpose for advanced users and third-party libraries
  - Includes usage examples for stateful components
  - Clarifies when to use class-based vs function-based components
- **Added**: README for `components/advance/` directory
  - Documents planned advanced components (DataTable, Chart, etc.)
  - Explains future roadmap for data science features
- **Added**: Component documentation for:
  - `Carousel` and `CarouselItem` - Image slideshow component
  - `Image` - Responsive image utilities
  - `Scrollspy` - Auto-updating navigation
  - `InstallPrompt` - PWA installation prompt

### Roadmap

- **Updated**: Phase 6 roadmap with comprehensive data science vision
  - v0.6.0: Data Foundations (DataTable, Chart, DataFrame integration)
  - v0.6.1: Advanced Data Components (Dashboards, Filters, Visualizations)
  - v0.6.2: Real-time & ML Integration (Live updates, Model metrics)
  - v0.6.3: Productivity & Polish (Pydantic forms, HTMX presets)
- **Added**: Competitive positioning vs Streamlit, Dash, and Panel
- **Added**: Target audience definition for data scientists and analysts

### Quality

- ✅ All 426 tests passing
- ✅ Ruff linting passed (0 errors)
- ✅ Mypy type checking passed (64 files)
- ✅ Black formatting applied
- ✅ 100% backward compatible (no breaking changes)

## [0.5.2] - 2026-01-18

### Added

- **PWA Support (`faststrap.pwa`)**: New module to make Faststrap apps installable.
  - `add_pwa()` helper for one-line PWA setup.
  - `PwaMeta` component for iOS/Android meta tags.
  - Automatic `manifest.json` generation.
  - Generic "Network-First" Service Worker (`sw.js`).
- **Mobile Components**:
  - `BottomNav` and `BottomNavItem` for mobile app navigation.
  - `Sheet` (Bottom Drawer) for modern mobile menus.
  - `InstallPrompt` for guiding users to install the app.
- **Documentation**: New `docs/PWA_GUIDE.md`.

## [0.5.1] - 2026-01-17

### Added

- **`mount_assets()` Helper Function**: Simplified static file mounting for user assets
  - Smart path resolution (handles relative and absolute paths automatically)
  - Auto-detects caller's directory using stack inspection
  - Validates directory exists before mounting
  - Auto-generates mount names from URL paths
  - Support for multiple directories with custom URL paths
  - Priority control for route ordering
  - Example: `mount_assets(app, "assets")` - one line instead of five!

### Fixed

- **CSS Bug**: Removed duplicate `animation` property in `.toast-fade-out` class (lines 90-91 in `core/assets.py`)
  - This duplicate could cause CSS parsing issues in some browsers
  - No functional impact, but improves code quality

### Documentation

- Added comprehensive examples for `mount_assets()` in function docstring
- Improved code quality: All tests passing (423 tests), ruff ✅, black ✅, mypy ✅

## [0.5.0] - 2026-01-16

### Added

- **Phase 5: Composed UI & Design System Layer**
  - **Image**: Responsive images with fluid, thumbnail, rounded, rounded circle, and alignment utilities
    - Lazy loading support with `loading="lazy"`
    - Dimension control with `width` and `height`
    - Accessibility with `alt` text
  - **Carousel**: Auto-play image sliders with controls, indicators, and fade transitions
    - `CarouselItem` component for individual slides with captions
    - Configurable interval, keyboard navigation, pause on hover
    - Dark variant for controls and indicators
  - **Placeholder**: Skeleton loading screens with glow/wave animations
    - `PlaceholderCard` - Pre-built card skeleton
    - `PlaceholderButton` - Button-shaped placeholder
    - Configurable size, color variants, and animations
  - **Scrollspy**: Auto-updating navigation based on scroll position
    - Offset configuration for fixed navbars
    - Smooth scroll support
    - Method configuration (auto, offset, position)
  - **SidebarNavbar**: Premium vertical sidebar for dashboards
    - `SidebarNavItem` component for individual items
    - Icon support with Bootstrap Icons
    - Light/dark themes, sticky positioning
    - Configurable width and collapsible mobile support
  - **GlassNavbar**: Premium glassmorphism navbar with blur and transparency
    - `GlassNavItem` component for individual items
    - Configurable blur strength (low, medium, high)
    - Transparency control (0.0-1.0)
    - Safari support with -webkit-backdrop-filter
  - **FeatureGrid**: Grid layout for feature sections (Pattern component)
  - **PricingGroup**: Horizontal pricing tier layout (Pattern component)

### Fixed

- **Critical Bug**: Fixed static file mounting issue with `fast_app()` where Bootstrap CSS and JS files returned 404 errors
  - Removed faulty `is_mounted()` check that prevented static files from mounting
  - Static files now mount correctly with both `FastHTML()` and `fast_app()` initialization patterns
  - Added error handling for duplicate mount attempts
  - **Impact**: Developers can now use `fast_app()` without workarounds

### Changed

- Component count: 45 → 51 components
- Updated examples with `phase5_demo.py` showcasing all new components
- Documentation updated to reflect Phase 5 completion

## [0.4.6] - 2026-01-03

### Added

- **Documentation Completion (95% Coverage)**:
  - Created 18 new component documentations (Select, Dropdown, Spinner, Progress, Breadcrumb, Pagination, Accordion, InputGroup, FloatingLabel, ButtonGroup, ListGroup, Drawer, Icon, Collapse, Effects, DashboardLayout, LandingLayout)
  - All docs include Bootstrap CSS class guides, HTMX integration examples, `set_component_defaults` usage, responsive design patterns, and accessibility best practices
  - Total: 43/45 components documented (NavbarModern and ConfirmDialog pending)
  
- **Examples Reorganization**:
  - Created new organized structure: `01_getting_started/`, `02_components/`, `03_real_world_apps/`, `04_advanced/`, `05_integrations/`
  - Comprehensive `examples/README.md` guide with learning paths
  - 4 beginner tutorials: hello_world.py, first_card.py, simple_form.py, adding_htmx.py
  - 3 complete real-world apps: blog (posts, comments, admin), calculator (HTMX-powered), tic-tac-toe game
  - Advanced examples: effects_showcase.py demonstrating all Fx animations

- **Project Files Updated**:
  - README.md: Updated component counts (45 total), documentation coverage stats, examples section
  - CHANGELOG.md: Added v0.4.6 entry
  - All project documentation reflects current state

### Changed

- Component count: 38 → 45 components
- Documentation coverage: 53% → 95%
- Examples: Scattered 28 files → Organized learning path

## [0.4.0] - 2026-01-01

### Added

- **Table** component with `THead`, `TBody`, `TRow`, `TCell`
- **Accordion** and `AccordionItem` components
- **ListGroup** and `ListGroupItem` components
- **Collapse** component
- **InputGroup** with prepend/append addons and `InputGroupText`
- **FloatingLabel** animated form inputs
- **Checkbox**, **Radio**, **Switch** form controls
- **Range** slider input

## [0.4.5] - 2026-02-01

### Added

- **Phase 4B: Enhanced Forms & Feedback**
  - **FileInput**: Enhanced file upload with preview, `multiple`, `accept` support
  - **Tooltip**: Contextual hints with auto-initialization (hover/focus)
  - **Popover**: Rich content overlays with title and content
  - **Figure**: Correctly styled images with captions
  - **ConfirmDialog**: Specialized Modal wrapper for destructive actions
  - **EmptyState**: Visual placeholder for empty data states
  - **StatCard**: Dashboard metric component with trends and icons
  - **Hero**: Jumbotron-style landing page section
- **New Documentation Site**:
  - Full **MkDocs** implementation with searchable API reference
  - Comprehensive "Getting Started" guides and component docs
  - Automated `mkdocstrings` integration for all components
- **Rebranding & Organization Migration**:
  - Migrated to `Faststrap-org` GitHub Organization
  - New **Navy Blue** professional theme with **Lightning Bolt** logo
  - Updated all internal links and asset CDN references

### Planned for Phase 5 (Dashboard & Layouts)

- Sidebar, Footer, DashboardLayout
- FormWizard, Stepper
- DataTable
- Timeline, Carousel, MegaMenu

---

## [0.3.1] - 2025-12-31

### Added

- **Enhanced attribute handling** in `convert_attrs()`:
  - Filter `None` and `False` values
  - Support `style` dict and `css_vars` dict
  - Structured `data={...}` and `aria={...}` dictionaries
- **CloseButton helper** for reusable close buttons in alerts, modals, drawers
- **Expanded Button component**:
  - `as_` to render as `<a>` or `<button>`
  - `full_width`, `active`, `pill` flags
  - `icon_pos`, `icon_cls`, `spinner_pos`, `spinner_cls`, `loading_text`
  - `css_vars` and `style` support
  - Better accessibility for loading state
- **Slot class overrides** for multi-part components:
  - `Card`: `header_cls`, `body_cls`, `footer_cls`, `title_cls`, `subtitle_cls`, `text_cls`
  - `Modal`: `dialog_cls`, `content_cls`, `header_cls`, `body_cls`, `footer_cls`, `title_cls`, `close_cls`
  - `Drawer`: `header_cls`, `body_cls`, `title_cls`, `close_cls`
  - `Dropdown`: `toggle_cls`, `menu_cls`, `item_cls`
- **Registry metadata** enabled for JS-requiring components (`Modal`, `Drawer`, `Dropdown`)
- **Theme layer**:
  - `create_theme()` for custom themes
  - Built-in themes (e.g., `"green-nature"`, `"blue-ocean"`, `"dark-mode"`)
  - Theme integration in `add_bootstrap()` and `get_assets()`
- **Centralized type definitions** in `core/types.py`
- **Component defaults system** with `resolve_defaults()` function
- **Optional IDs** with deterministic UUID generation for `Modal` and `Drawer`
- **Demo app** showcasing all enhancements (`examples/demo_all.py`)

### Changed

- Fixed duplicate assembly bug in `Modal`
- Updated exports in `__init__.py` to include theme utilities
- Improved consistency in close button usage across components
- Bumped version to 0.3.1

### Fixed

- Modal assembly duplication
- Close button class handling in `Alert`, `Modal`, `Drawer`

---

## [0.3.0] - 2025-12-12

### Phase 3 Complete: 8 New Components Added

FastStrap now includes 20 total components.

#### Added - Navigation (4)

- **Tabs**: Navigation tabs and pills with content panes. Support for vertical layout and HTMX mode.
- **Dropdown**: Contextual menus with split button support and directional control ("---" dividers).
- **Breadcrumb**: Navigation trail with icon support and auto-active states.
- **Pagination**: Page navigation with range customization and size variants.

#### Added - Forms (2)

- **Input**: Full HTML5 type support, labels, help text, and ARIA accessibility.
- **Select**: Single/multiple selection modes with default selection support.

#### Added - Feedback (2)

- **Spinner**: Border and grow animation types with color variants.
- **Progress**: Percentage-based bars with striped/animated styles and stacked support.

#### Added - Core Features

- **Centralized `convert_attrs()`**: Consistent HTMX attribute handling (`hx_get` -> `hx-get`).
- **Default Favicon**: Built-in SVG favicon injected automatically via `add_bootstrap()`.

### [0.2.3] - 2025-12-09

#### Added

- **Developer Templates**: Boilerplate for rapid component and test development.
- **Organization**: Components grouped into `forms/`, `display/`, `feedback/`, `navigation/`, and `layout/`.

#### Fixed

- **Critical**: Local Bootstrap assets correctly included in PyPI wheel for offline usage.

### [0.2.2] - 2025-12-09

#### Added

- Interactive demo with HTMX theme toggle and toast triggers.
- Proven zero-JS interactive patterns.

### [0.2.0] - 2025-12-08

First production-ready release with 12 core components.

### [0.1.0] - 2025-12-05

Initial release establishing the foundation.

[0.8.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.7.0...v0.8.0
[0.9.1]: https://github.com/Faststrap-org/Faststrap/compare/v0.9.0...v0.9.1
[0.7.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.5.9...v0.6.0
[0.5.9]: https://github.com/Faststrap-org/Faststrap/compare/v0.5.8...v0.5.9
[0.5.8]: https://github.com/Faststrap-org/Faststrap/compare/v0.5.6.post3...v0.5.8
[0.4.5]: https://github.com/Faststrap-org/Faststrap/compare/v0.4.0...v0.4.5
[0.4.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/Faststrap-org/Faststrap/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.2.3...v0.3.0
[0.2.3]: https://github.com/Faststrap-org/Faststrap/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/Faststrap-org/Faststrap/compare/v0.2.0...v0.2.2
[0.2.0]: https://github.com/Faststrap-org/Faststrap/compare/v0.1.0...v0.2.0

---

## Semantic Versioning

- **MAJOR**: Breaking changes that require user action
- **MINOR**: New features, enhancements, or non-breaking changes
- **PATCH**: Bug fixes and internal improvements

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct, and the process for submitting pull requests.

