# Codex Prompt — Faststrap Motion Phase 0 Read-Only Audit



You are auditing the existing Faststrap repository before any implementation work on **Faststrap Motion**, the framework's GSAP integration.



## Mission



Produce a precise, repository-grounded audit of the current GSAP integration and a phased implementation plan aligned with `FASTSTRAP_MOTION_SPEC.md`.



**This is Phase 0: READ ONLY. Do not modify, create, delete, rename, format, or auto-fix any repository file.** Do not update dependencies. Do not generate implementation code into the repository. You may run existing tests and read-only inspection commands.



## Scope guard



- Focus on GSAP and its Faststrap integration.

- Three.js is frozen at its current state. Do not expand or redesign it.

- Do not introduce another animation engine.

- Do not propose React, Tailwind, shadcn, or a mandatory bundler.

- Do not assume the specification's proposed module layout is the repository's current structure.

- Do not assume any API or test exists until you verify it.



## Inspect the actual repository



Start by identifying the repository root, branch, working-tree status, package layout, and project conventions.



Inspect at least the following if present; discover the actual equivalent if paths differ:



- `src/faststrap/integrations/gsap.py`

- `src/faststrap/integrations/__init__.py`

- `src/faststrap/__init__.py`

- `src/faststrap/utils/static_management.py`

- Existing HTMX integration and lifecycle utilities (including `src/faststrap/static/js/faststrap-htmx.js` for HTMX 2/4 event mapping)

- Existing JavaScript/static runtime files (and CSP compatibility of `GSAP_INIT_SCRIPT` vs external `static/js/faststrap-gsap.js`)

- GSAP-related tests (`tests/test_integrations_gsap.py`, including checking what `test_gsap_assets_include_cdn_and_runtime_script` asserts)

- Documentation and examples referencing GSAP, motion, animation, HTMX, or asset registration

- `pyproject.toml`, setup configuration, package-data rules, lock files, and build configuration

- CI workflows (`.github/workflows/test.yml` — verify whether Playwright/browser tests run in CI) and existing Python/JS/browser test configuration



Use exact paths and symbol names in your report. Clearly distinguish verified facts from recommendations.



## Required investigation



### A. Public API inventory

- List every exported GSAP-related symbol, import path, constructor, function, preset, and documented usage.

- Record function signatures, defaults, return types, generated HTML/attributes, and registration side effects.

- Identify compatibility-sensitive behaviour.

- Compare docs/examples with implementation and note drift.



### B. Runtime and lifecycle

Trace exactly how initialization occurs on:

- Initial page load.

- HTMX `afterSwap` and/or `afterSettle`.

- HTMX cleanup/removal/replacement.

- Repeated initialization of an existing subtree.

- Responsive breakpoint changes.

- Reduced-motion preference.

- Browser back-forward cache if supported.



Verify whether the supplied scope root is included or only its descendants are queried. Identify duplicate listener, duplicate trigger, stale reference, and detached-node risks. Determine whether animations have scoped ownership and cleanup.



### C. GSAP version and plugin strategy

- Identify the actual pinned GSAP version and every CDN/static URL.

- Verify whether core and plugin versions match.

- Identify which plugins are loaded, registered, or merely documented.

- Check current official GSAP documentation and release/package metadata for the stable version.

- Do not upgrade anything during this audit.

- Record licensing/distribution considerations and plugin availability uncertainties.



### D. Configuration and security

- Trace Python configuration into HTML/JS.

- Check JSON serialization, escaping, selector handling, and injection risks.

- Identify whether arbitrary GSAP vars are supported.

- Identify callback serialization limitations.

- Check whether assets are deduplicated and registration is idempotent.



### E. Tests and baseline

- Run the relevant existing test suite and broader suite where practical.

- Record exact commands, exit codes, and failures.

- Do not repair failures.

- Identify test gaps, especially root-node initialization, repeated HTMX swaps, scoped cleanup, reduced motion, plugin registration, and browser behaviour.

- If a command cannot run, explain why rather than implying it passed.



### F. Packaging and docs

- Verify static JS/CSS assets are included in built distributions.

- Inspect wheel/sdist configuration and clean-install assumptions.

- Identify missing docs, broken examples, or APIs described but not implemented.



## Required output format



Return a structured report with these sections:



1. **Executive assessment** — current maturity and the most important risks.

2. **Repository map** — exact relevant paths and responsibilities.

3. **Verified public API inventory** — symbols, signatures, defaults, exports.

4. **Current runtime flow** — initial load, HTMX, cleanup, responsive, reduced motion.

5. **GSAP and plugin inventory** — actual versions, URLs, registration, availability.

6. **Test baseline** — commands, results, failures, environment limitations.

7. **Findings by severity** — Critical / High / Medium / Low, each with evidence and impact.

8. **What is already good and must be preserved.**

9. **Specification gap matrix** — Existing / Partial / Missing / Not applicable for each relevant capability.

10. **Backward-compatibility risks.**

11. **Recommended module boundaries** — only if justified by actual code.

12. **Phased implementation plan** — small, testable phases with acceptance criteria.

13. **Open questions requiring owner approval.**

14. **Explicit statement that no repository files were changed.**



For each finding, include:

- Exact file path and symbol or line range.

- What the code currently does.

- Why it is a problem or strength.

- A concrete verification/test recommendation.

- Confidence: verified / likely / unknown.



Do not pad the report with generic GSAP explanations. Prioritize evidence from this repository.



## Stop condition



After delivering the audit and plan, stop. Do not start Phase 1, do not modify files, and do not assume approval. Wait for the owner to review the report and authorize the next phase.
