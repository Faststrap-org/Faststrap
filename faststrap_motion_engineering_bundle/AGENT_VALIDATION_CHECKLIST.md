# Faststrap Motion — Independent Validation Checklist



Use this checklist for Antigravity or any independent reviewer. Review the repository and actual diffs; do not rely solely on the implementation agent's summary.



**Self-validation run:** See [`SELF_VALIDATION_REPORT.md`](SELF_VALIDATION_REPORT.md) for this pass's item-by-item status and evidence. The checkboxes and reviewer conclusion below are intentionally reserved for a separate reviewer; the self-review does not sign them on that reviewer's behalf.



## 1. Scope and architecture



- [ ] Changes are limited to the approved Faststrap Motion phase.

- [ ] Three.js has not been expanded or modified without explicit approval.

- [ ] No additional animation engine was introduced.

- [ ] No React/Tailwind/shadcn or mandatory bundler dependency was added.

- [ ] Existing Faststrap architecture and conventions are respected.

- [ ] Public API changes are intentional, documented, and compatible.



## 2. Public API and Python layer



- [ ] Existing symbols, imports, signatures, and defaults remain compatible.

- [ ] New configuration is typed and validated appropriately.

- [ ] GSAP-native vars remain extensible.

- [ ] Timelines support sequencing, labels, nesting, and position parameters as promised.

- [ ] Python callbacks are not misleadingly represented as serializable browser callbacks.

- [ ] HTML/JSON serialization is safe against malformed input and injection.

- [ ] App registration and asset inclusion are idempotent.



## 3. Runtime and lifecycle



- [ ] Browser runtime lives in external `static/js/faststrap-gsap.js` with no Python-generated inline executable JS, no `eval()`, and strict CSP compatibility (`Q-11`).

- [ ] `window.FaststrapGsap` exposes `init(root)`, `destroy(root)`, `refresh()`, `register(name, factory)`, and `get(id)`, and emits `fs:gsap:mount`, `fs:gsap:complete`, `fs:gsap:destroy`.

- [ ] `HTMX` 2 and 4 swaps (normal, `outerHTML`, `append`, OOB, and HTMX 4 morph swaps) all work via `FaststrapHtmx`, without resetting animations on existing elements when appending (`R-01`..`R-05`).

- [ ] History snapshots (HTMX 2 snapshot & HTMX 4 optional `history-cache`) revert animations before save and reinitialize cleanly on restore (`R-06`).

- [ ] Scroll measurements refresh (batched) after relevant image/font load or swap height changes (`R-07`).

- [ ] Anti-flash progressive enhancement: HTML is visible by default, runtime applies prep state only after confirming GSAP/plugin availability, bounded timeout reveals content if init fails, and missing/invalid config never leaves content hidden (`R-08`..`R-10`, `Q-09`).

- [ ] Initial page load works.

- [ ] Initialization includes the scope root and matching descendants.

- [ ] Repeated initialization does not duplicate animations or listeners.

- [ ] HTMX append works.

- [ ] HTMX replacement works.

- [ ] HTMX removal performs cleanup before detachment.

- [ ] Cleanup is scoped to resources owned by Faststrap Motion.

- [ ] Detached DOM nodes are not retained.

- [ ] ScrollTrigger refresh is correctly timed and not excessively repeated.

- [ ] Browser history/back-forward behaviour is not regressed.



## 4. Responsive and accessibility



- [ ] Responsive animations revert when media conditions change.

- [ ] Reduced motion is honoured on initial load.

- [ ] Reduced-motion preference changes while the page is open are handled.

- [ ] Content remains readable if JavaScript fails.

- [ ] Content remains readable if animation is disabled.

- [ ] Focus order and visible focus are preserved.

- [ ] Drag/gesture interactions have keyboard-accessible alternatives.

- [ ] Text splitting preserves accessible semantics.

- [ ] No default scroll hijacking is introduced.



## 5. Plugins and assets



- [ ] Core and plugin versions are compatible and pinned deliberately.

- [ ] Only requested plugins are loaded.

- [ ] Plugin registration is deduplicated.

- [ ] Missing/unavailable plugins fail clearly.

- [ ] CDN/static asset paths are verified.

- [ ] Premium/restricted plugin availability and licensing are checked.

- [ ] ScrollSmoother remains opt-in.

- [ ] GSAP stable release is used, not an unreviewed beta.



## 6. Performance



- [ ] Common motion uses performant properties where appropriate.

- [ ] Layout reads/writes are not needlessly interleaved.

- [ ] Large lists do not create excessive triggers or listeners.

- [ ] Runtime payload is reasonable.

- [ ] Cleanup prevents leaks after repeated swaps.

- [ ] No per-frame server or Python interaction is required.



## 7. Tests and packaging



- [ ] New behaviour has focused automated tests.

- [ ] Regression tests cover discovered defects.

- [ ] Browser tests cover dynamic content, HTMX 2/4 + history, and relevant plugin behaviour at 375/768/1280px, and run in CI (`T-02`, `T-03`, `T-08`).

- [ ] Tests serve GSAP locally without CDN dependency (`T-09`).

- [ ] All 14 post-integration demonstrations in `PRACTICAL_DEMONSTRATION_EXAMPLES.md` run locally using real Faststrap Motion APIs (no fabricated names) and pass responsive, reduced-motion, and JS-off checks (`Gate E`).

- [ ] For each requirement ID (`R-*`, `A-*`, `Q-*`, `T-*`, `C-*`, `P-*`, `W-*`), report **PASS**, **FAIL**, **PARTIAL**, **NOT TESTED**, or **NOT APPLICABLE** with evidence, and conclude **APPROVED** / **APPROVED WITH CONDITIONS** / **REJECTED**.

- [ ] Reduced-motion behaviour is tested.

- [ ] Console errors and duplicate triggers/listeners are checked.

- [ ] Full relevant test suite passes.

- [ ] Wheel/sdist include required runtime assets.

- [ ] Clean installation works.

- [ ] Documentation examples run against the real API.



## 8. Reviewer report



For each issue, record:

- Severity: Critical / High / Medium / Low.

- Exact file and line/symbol.

- Reproduction or verification evidence.

- User impact.

- Required correction.

- Whether it blocks phase sign-off.



### Sign-off



- [ ] No critical/high issues remain.

- [ ] Medium/low issues are documented and accepted or scheduled.

- [ ] Implementation matches the approved phase scope.

- [ ] Evidence is sufficient to approve the next phase.



**Reviewer conclusion:** Approve / Approve with follow-ups / Reject pending fixes.
