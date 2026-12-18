# Coding Agent Kickoff — Faststrap Motion



You are the implementation agent for **Faststrap Motion**, the effort to mature Faststrap's existing GSAP integration into a production-ready, Python-first motion system.



Read these files before acting:



1. `README.md`

2. `FASTSTRAP_MOTION_SPEC.md`

3. `PHASE_0_READ_ONLY_AUDIT_PROMPT.md`

4. `AGENT_VALIDATION_CHECKLIST.md`



## Project intent



Faststrap is a Python-first FastHTML framework with Faststrap components and a preference for minimal JavaScript. The goal is to make premium, modern web motion practical through a well-designed Python API while preserving direct access to GSAP.



The browser remains responsible for executing GSAP. Python provides configuration, markup, asset registration, and a coherent developer experience.



## Non-negotiable scope



- GSAP maturity is the priority.

- Freeze Three.js at its current implementation. Do not expand it.

- Do not add another animation engine.

- Do not turn this into a visual no-code animation editor.

- Do not introduce React, Tailwind, shadcn, or a mandatory Node bundler.

- Do not rewrite unrelated framework systems.

- Do not break existing public APIs without explicit approval.



## Your first task: Phase 0 only



Use `PHASE_0_READ_ONLY_AUDIT_PROMPT.md` exactly as the first task.



Do not edit the repository during Phase 0. Inspect actual files and report evidence. Establish the test baseline. Identify confirmed defects, compatibility risks, and a realistic phased plan.



When complete, stop and wait for owner approval.



## After Phase 0 approval



Do not implement everything at once. Work in small, reviewable phases:



1. Core reliability (Phase 1 / Wave 0): external CSP-safe `static/js/faststrap-gsap.js` runtime, `window.FaststrapGsap` (`init`, `destroy`, `refresh`, `register`, `get`) + lifecycle events, root-plus-descendant initialization (`outerHTML` fix), idempotency, scoped `gsap.context()`/`gsap.matchMedia()` ownership, cleanup, HTMX 2 & 4 + OOB + history lifecycle (via `FaststrapHtmx`), non-flash progressive enhancement with bounded timeout, GSAP `3.15.1` upgrade, and Playwright browser tests in CI.

2. Core composition (Phase 2): tweens, **first-class timelines** (`GsapTimeline`, `Step`, position parameters, labels, nesting, named timeline access), stagger/keyframes, generic GSAP vars, `register(name, factory)` escape hatch, and `quickTo`/`quickSetter` where appropriate.

3. Scroll: ScrollTrigger, then ScrollTo; ScrollSmoother separately and opt-in.

4. Text/SVG plugins: only after confirming availability, version compatibility, and licensing.

5. Interaction/layout: Flip, Draggable, Inertia, Observer, keyboard alternatives.

6. Presets, docs, and post-integration practical demonstrations (`PRACTICAL_DEMONSTRATION_EXAMPLES.md`: build `DEMO-01`..`DEMO-14` only after core integration passes its acceptance gates).

7. Release hardening: tests, packaging, clean install, performance, changelog.



The owner may change this order based on audit evidence. Never assume approval for the next phase.



## Engineering standards



- Follow existing Faststrap code style and architecture.

- Use exact current public APIs and official GSAP documentation.

- Preserve existing import paths and behaviour.

- Prefer generic GSAP vars over a Python method for every CSS property.

- Timelines must support real GSAP sequencing and position parameters.

- Load plugins selectively.

- Ensure assets and plugin registration are deduplicated.

- Serialize configuration safely; never build executable JS by unsafe string concatenation.

- Do not pretend Python callables can be serialized into browser callbacks.

- Every integration-created animation/trigger/observer/listener must have a cleanup owner.

- Never globally kill unrelated application animations.

- Ensure initialization handles the supplied root element as well as matching descendants.

- Keep content visible and usable when JS fails or reduced motion is enabled.

- Native browser scrolling remains default.

- Keep Three.js untouched.



## Test and evidence standards



For every phase:

- Add tests for the behaviour being introduced or fixed.

- Run focused tests, then the broader relevant suite.

- Report exact commands and results.

- Do not say tests pass if they were not run.

- Add browser-level tests for HTMX lifecycle, scrolling, accessibility, and dynamic content where appropriate.

- Check package artifacts and clean installation before release.



## Collaboration



Codex is the implementation owner. Antigravity is the independent validator.



After each phase, provide:

- Summary of changes.

- Exact files changed.

- Public API changes, if any.

- Tests added and commands run.

- Test results and known limitations.

- Compatibility risks.

- Questions requiring owner decisions.



Do not self-approve a phase. Wait for the owner and independent reviewer to sign off before moving on.



## Start now



Begin with the read-only audit. Do not implement Phase 1 in the same run.
