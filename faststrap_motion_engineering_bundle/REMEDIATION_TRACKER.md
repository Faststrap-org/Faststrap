# Faststrap Motion Remediation Tracker



**Purpose:** Track the gaps found during independent review of the Antigravity implementation until Faststrap Motion satisfies its engineering contract.



**Authority:** `FASTSTRAP_MOTION_SPEC.md`, `AGENT_VALIDATION_CHECKLIST.md`, and `PRACTICAL_DEMONSTRATION_EXAMPLES.md`. Repository source, tests, built artifacts, and browser behavior are the evidence. A passing Python test alone does not prove runtime behavior.



**Current status:** All RM implementation work is complete locally. Release approval is pending a GitHub Actions run and the independent reviewer checklist. No claim of external sign-off is made here.



**v0.11 documentation and verification update (2026-12-18):** candidate docs now include overview, quick start, scroll/interactions, timelines, plugins/assets, browser runtime, API reference and migration; generated LLM references were refreshed and `mkdocs build --strict` passed. The latest local run reports 1,190 full-suite tests and 26 browser tests passed, with Black, Ruff, mypy, JS syntax, wheel/sdist build, and diff check also passing. This still does not close physical-device, assistive-technology, HTMX 4 history-cache, interactive dev-tool, independent-review, or remote-CI boundaries. See `PROJECT_STATUS_AND_NEXT_STEPS.md` and the reconciled ledger for live status.



## Working rules



- Keep each fix focused and reviewable; the overall effort can proceed as one coordinated completion pass.

- Preserve existing public imports, signatures, defaults, and `data-fs-gsap*` behavior unless a reviewed migration requires otherwise.

- Keep Three.js unchanged and GSAP optional. Do not bundle GSAP or plugins without verified distribution terms.

- For each item, record code changes, commands, results, and any remaining limits before marking it done.

- Do not mark a requirement passed based only on generated markup or a stub where actual browser/plugin behavior is required.

- Keep this file current as work proceeds; this is the shared source of status for the remaining gaps.



## Priority tracker



| ID | Priority | Area | Status | Completion evidence |

|---|---|---|---|---|

| RM-01 | P0 | Browser test checkout imports and startup diagnostics | Complete locally; CI pending | Temporary server imports this checkout's `src/` tree and fails immediately with captured startup output. Full local browser suite passes; remote CI execution remains external. |

| RM-02 | P0 | Python/runtime tween and timeline contract | Complete locally | Real GSAP 3.15.1 browser assertions verify timeline `fromTo`, keyframe playback, labels, nested timeline placement, and tweened values; stub browser verifies component scoping, controls, positions, and `on_scroll`. |

| RM-03 | P0 | Helper discovery and plugin behavior | Complete locally with documented boundaries | Real pinned GSAP exercises ScrollTrigger, batch, SplitText, DrawSVG, MorphSVG, coordinate MotionPath, Draggable+Inertia, Observer, ScrollSmoother, Flip, and live reduced-motion behavior. All 21 registered plugin filenames exist in the pinned npm distribution; GSDevTools/MotionPathHelper interactive flows remain unverified. |

| RM-04 | P0 | Ownership and teardown | Complete locally | Real GSAP teardown returns trigger, SplitText, Draggable, Observer, and ScrollSmoother resources to baseline. Stub browser verifies owned control/scroll-to listeners, scroll tween, and custom-effect disposer cleanup. |

| RM-05 | P0 | HTMX 2/4 swap and history lifecycle | Complete locally | Real browser matrix covers replacement, `outerHTML`, append, OOB, morph, history save/restore and back/forward for both supported engines. `pytest tests/browser/ -m browser --no-cov -q` passes with the pinned local HTMX 2.0.7/4.0.0 distributions. |

| RM-06 | P0 | Reduced motion and failure-safe progressive enhancement | Complete locally | Browser verifies initial and changed reduced-motion preferences, no-JS content visibility, malformed JSON, missing GSAP/plugin visible fallback and retry, and strict-CSP external runtime initialization. |

| RM-07 | P1 | Plugin URLs, registration, and asset hosting | Complete locally | Tests verify exact 3.15.1 CDN paths, custom asset base, static URL fallback, selective/idempotent tags, excluded plugins, all 21 plugin files in npm dist, and license guidance in integration docs. |

| RM-08 | P1 | Browser coverage and CI reliability | Complete locally; CI pending | CI workflow installs pinned HTMX 2/4, GSAP and morphdom assets and sets `FASTSTRAP_REQUIRE_BROWSER=1`. Required browser matrix passes locally at 375/768/1280px (**26 passed**); remote GitHub Actions execution remains pending. |

| RM-09 | P1 | Fourteen practical demos | Complete locally | All 14 demos serve HTTP 200 and render without horizontal overflow at 375/768/1280px under reduced motion; every demo retains readable body content with JavaScript disabled. DEMO-12 outerHTML replacement, OOB update, and append automatically mount GSAP roots with real HTMX 2.0.7 and 4.0.0 plus GSAP 3.15.1 at all three viewports. |

| RM-10 | P1 | Docs and generated references | Complete locally | Regenerated `docs/llms.txt` and `docs/llms-full.txt`; `mkdocs build --strict` passes. Demo checkout/install instructions and current GSAP license guidance are documented. |

| RM-11 | P1 | Package artifacts and clean install | Complete locally | Wheel and sdist build successfully; installed wheel imports `GsapTimeline`, contains `static/js/faststrap-gsap.js`, and the supported `/static/js/faststrap-gsap.js` route returns HTTP 200. |

| RM-12 | P1 | Full project/release gate | Local gate complete; external sign-off pending | Full pytest (**1,190 passed**), mypy, Black, Ruff, strict docs build, browser matrix (**26 passed**), wheel/sdist build containing the runtime asset, and diff checks were verified locally. The independent checklist is unsigned and GitHub Actions has not run against the pushed candidate; release approval remains pending those gates. |



## Initial verified findings



These findings came from the independent review and should be rechecked after changes:



1. The focused Python checks passed: `tests/test_integrations_gsap.py` plus `tests/test_motion_demos.py` reported 32 passed. Mypy, Ruff, and Black passed.

2. Resolved locally: the browser test initially imported an installed Faststrap without `GsapTimeline`; after checkout `PYTHONPATH` was added, it exposed the HTMX root-mount failure. The failure is now gone in the browser test run with both smoke and lifecycle tests passing. The complete HTMX 2/4 lifecycle matrix remains open under RM-05.

3. Fixed for plain tweens: `Gsap.attrs(method="fromTo", vars=..., to_vars=...)` now passes start and end vars in their intended positions. Browser assertions cover this API path. Further timeline-level `fromTo` evidence remains open under RM-02.

4. Partially fixed: timeline `Step` keyframes now reach GSAP vars and timeline `fromTo` now separates end vars from start vars. The runtime test still needs explicit assertions for these timeline cases, position parameters, and nesting (`gsap.py` around `Step.to_dict`; runtime around `buildTimeline`).

5. Fixed: `data-fs-gsap-scroll` is now part of runtime target discovery, and the browser fixture verifies a `Gsap.on_scroll()` element mounts. Actual scroll-trigger behavior with real GSAP remains unverified.

6. `Gsap.draggable(inertia=True)` requests `InertiaPlugin`, while runtime setup must be checked to ensure the Draggable instance receives the inertia option and dependencies are validated.

7. The formal RM-05 lifecycle matrix remains open for morph and history save/restore/back-forward behavior under both HTMX versions. RM-09 now covers DEMO-12 replacement, OOB, and append under both engines at the required widths.

8. Historical finding, superseded by RM-11 evidence below: wheel/sdist inclusion and clean wheel installation were later verified in the temporary build environment.



## Work log



### 2026-12-17 — Tracker created; RM-01 complete locally; RM-02 started



- Added this tracker before implementation work so remaining gaps and their evidence have one durable home.

- `tests/browser/test_gsap_lifecycle.py`: added checkout `src/` to the temporary server's `PYTHONPATH`, detect early server exit, and report captured startup output; reformatted the test.

- Extended that browser scenario to assert that `fromTo` receives separate start/end vars and that `Gsap.on_scroll()` declarations mount.

- Verified: with the shared `.venv`, `PYTHONPATH` set to the checkout `src/`, and repo-local pytest basetemp, `pytest tests/browser/ -m browser --no-cov -q` -> **2 passed**. After the runtime edits, `pytest tests/browser/ tests/test_integrations_gsap.py -m browser --no-cov -q` -> **2 passed, 17 deselected** (the `browser` marker intentionally excludes Python-only API tests). `black --check tests/browser/test_gsap_lifecycle.py` and `ruff check tests/browser/test_gsap_lifecycle.py tests/test_integrations_gsap.py` -> **passed**.

- Runtime changes in `src/faststrap/static/js/faststrap-gsap.js`: added `data-fs-gsap-scroll` to target discovery; corrected plain tween `fromTo` to pass start vars separately from end vars and moved tween-level controls/keyframes to the end vars; timeline step `fromTo` now passes configured end vars and copies tween controls; timeline keyframes now reach GSAP vars.

- Remaining RM-02 work: exercise remaining timeline controls and verify behavior against real GSAP; the current browser fixture uses a deterministic local GSAP stub.

- Caution: the current browser fixture asserts ordinary `fromTo` argument shape and standalone scroll-helper mounting. It does not yet assert timeline `fromTo`, keyframe playback, nested timeline sequencing, or real GSAP semantics; RM-02 stays in progress.

- `py -3.13 -m pytest tests/test_integrations_gsap.py tests/test_motion_demos.py -q` -> **32 passed** after these changes.



### 2026-12-17 â€” RM-02 timeline argument and sequencing slice



- Extended `tests/browser/test_gsap_lifecycle.py` to record GSAP timeline operations and assert component-scoped targets, a label and label-relative positions, `fromTo` start/end variable separation, timeline controls on end vars, keyframe forwarding, and nested timeline placement.

- Browser verification with the shared `.venv`, checkout `src/` on `PYTHONPATH`, and repo-local basetemp: `pytest tests/browser/test_gsap_lifecycle.py -m browser --no-cov -q` -> **1 passed**.

- Python integration/demo checks: `py -3.13 -m pytest tests/test_integrations_gsap.py tests/test_motion_demos.py -q` -> **32 passed**.

- Static checks: `py -3.13 -m black tests/browser/test_gsap_lifecycle.py` reformatted the fixture; subsequent `py -3.13 -m black --check tests/browser/test_gsap_lifecycle.py` and `py -3.13 -m ruff check tests/browser/test_gsap_lifecycle.py tests/test_integrations_gsap.py` -> **passed**.

- Limitation: the browser fixture is a local GSAP stub, so it proves Faststrap's call shapes and orchestration, not GSAP's real playback semantics. RM-02 remains in progress.



### 2026-12-17 â€” RM-03/RM-04 helper and teardown slice



- Runtime teardown now binds control and scroll-to click handlers to owned records. `destroy(root)` removes matching handlers, resets mount flags for safe remount, and kills an active scroll tween created by that link.

- Expanded the browser lifecycle fixture to exercise `Gsap.on_scroll()`, `Draggable` with `InertiaPlugin`, `ScrollSmoother` opt-in/kill, missing-plugin visible fallback and retry after availability, plus control and scroll-to teardown.

- Verified: focused browser lifecycle test -> **1 passed**; GSAP integration/demo Python tests -> **32 passed**; Black and Ruff checks passed after formatting.

- Limitation: plugin behavior remains stub-backed, and RM-03/RM-04 still require the full helper inventory, real plugin distribution/license validation, ScrollTrigger resource ownership, and broader HTMX teardown cases.



### 2026-12-17 â€” RM-06 progressive enhancement coverage



- Extended the browser lifecycle scenario to emulate reduced motion and assert no tween starts while content is visible; malformed GSAP JSON still mounts safely; a JavaScript-disabled browser context still renders readable server-side content.

- Verified the expanded lifecycle scenario -> **1 passed** in headless Chromium.

- RM-06 remains in progress: missing-GSAP behavior, strict CSP, and live preference-change transitions still need direct browser evidence.



### 2026-12-17 â€” Demo ImportError and checkout selection



- Reproduced the reported failure source: the inherited `PYTHONPATH` places the sibling Faststrap v0.10.1 source ahead of this checkout, and that older package does not export `GsapTimeline`. The active checkout exports it from `faststrap.__init__`.

- Added a small checkout-source bootstrap to all 14 `examples/motion_demos/*/app.py` launchers before their Faststrap imports; documented editable installation and why the demos prefer the local checkout in `examples/motion_demos/README.md`.

- Verified with the stale inherited `PYTHONPATH`: all 14 modules import `faststrap` from this checkout and each demo's home route returns **HTTP 200**. Ruff passes for the demo tree.

- RM-09/RM-10 remain in progress because this verifies imports and server rendering only; advertised interactions, all viewports, reduced-motion/JS-off for every demo, DEMO-12 under both HTMX versions, and generated docs still need coverage.



### 2026-12-17 â€” Coordinated closure pass



- Real-engine verification: pinned GSAP 3.15.1 ran the timeline playback contract and real plugin mount/teardown checks in Chromium. The complete repository suite reported **1,165 passed** before the final tracker/docs/package additions; focused browser + Motion tests then reported **36 passed**.

- Closed locally: RM-02, RM-03, RM-04, RM-06, RM-07, RM-10, and RM-11, with evidence summarized in the tracker rows. RM-01 has full local browser evidence but awaits the repository's external CI run.

- RM-10 verification: `python scripts/generate_llms.py` regenerated both LLM references; `mkdocs build --strict` completed successfully.

- RM-11 verification: `python -m build --wheel --sdist --no-isolation --outdir %TEMP%\\faststrap-motion-artifacts` built both artifacts; a temporary environment installed the wheel and served the packaged runtime at `/static/js/faststrap-gsap.js` with HTTP 200. The runtime asset was 39,171 bytes.

- Plugin distribution verification: every one of the 21 names in `GSAP_PLUGINS` maps to a file present in the pinned `gsap@3.15.1` npm distribution. The integration test now asserts exact-version CDN URLs and `static_url` fallback.

- Demo browser probe at 375px: DEMO-12's HTMX 2 outerHTML, OOB, append, and remount flow passed. The same flow with real HTMX 4 performs the server swap, and the bridge receives the new event, but the runtime does not automatically mark/mount the replacement root; manual `FaststrapGsap.init()` does mount it. RM-09 therefore remains open until automatic remount is fixed and the advertised demo matrix passes.

- Full release gate remains open: no remote CI run was initiated, and RM-08/RM-12 still require the supported viewport/lifecycle matrix and independent checklist sign-off.

- Final verification after the closure edits: `pytest -q --no-cov` -> **1,165 passed**; `mypy src/faststrap --exclude 'src/faststrap/templates/.*'`, `black --check src/faststrap tests`, and `ruff check src/faststrap tests examples/motion_demos` all passed; `mkdocs build --strict` passed; wheel and sdist rebuilt, then the wheel was force-installed into the temporary environment and its packaged runtime route returned **HTTP 200**.



### 2026-12-17 - RM-09 demo and HTMX 4 lifecycle closure



- Fixed `FaststrapHtmx.swap()` normalization: when an `outerHTML` swap reports the now-detached target, the bridge resolves the live replacement by id, or returns `document` so lifecycle clients can scan inserted content.

- Added real browser coverage in `tests/browser/test_motion_demo_htmx.py`: outerHTML remount, OOB status update, append remount, responsive overflow check, and reduced-motion mode under HTMX 2.0.7 and HTMX 4.0.0 with GSAP 3.15.1 at 375/768/1280px -> **6 passed**.

- Added `tests/browser/test_motion_demos_render.py`: all 14 demo routes render successfully at 375/768/1280px without horizontal overflow under reduced motion, and retain readable server-rendered content with JavaScript disabled -> **14 passed**.

- This closes RM-09's documented demo and lifecycle acceptance checks. It does not constitute a visual design review of every demo or a browser audit of every individual demo control.



### 2026-12-17 - Local remediation and release-gate closure



- Completed RM-05's full HTMX 2/4 lifecycle matrix: `pytest tests/browser/ -m browser --no-cov -q` -> **23 passed** across pinned HTMX 2.0.7 and 4.0.0, GSAP 3.15.1, morph swaps, append, OOB, navigation history, three viewport widths and all 14 demo render/JS-off checks.

- Browser workflow now installs those exact test assets and sets `FASTSTRAP_REQUIRE_BROWSER=1`, so missing Playwright or required distributions fail the job instead of silently skipping the browser contract (RM-08 local completion; GitHub run pending).

- Full repository suite after lifecycle work: `pytest -q --no-cov` -> **1,185 passed, 9 warnings**. `mypy src/faststrap --exclude 'src/faststrap/templates/.*'` passed. Black initially identified four unformatted browser tests; after formatting, `black --check src/faststrap tests` passed (299 files unchanged), as did `ruff check src/faststrap tests examples/motion_demos`.

- Documentation gate: `mkdocs build --strict` passed. Packaging: built wheel and sdist with `python -m build --wheel --sdist --no-isolation`; artifacts were written outside the repository under `%TEMP%\\faststrap-motion-final-artifacts`.

- Local release-gate evidence is recorded (RM-12), but no CI run was initiated because these workspace changes are not pushed, and the independent checklist in `AGENT_VALIDATION_CHECKLIST.md` remains for a separate reviewer. Therefore all RM implementation gaps are closed locally; release approval is still pending those two external checks.

- Demo source review: the catalogue demonstrates breadth, but most pages use the same reveal/stagger vocabulary and placeholder content. DEMO-09 uses text-only image placeholders; DEMO-13 exposes playback controls without a clear instructional scene; DEMO-14 is a compact control form rather than a designed learning surface. See `FLAGSHIP_DEMO_EXAMPLES_PLAN.md` for the next design and implementation brief. RM-09 functional acceptance remains closed; visual redesign is follow-up scope.

- Ran the complete validation checklist and assigned statuses to all 88 in-scope requirement IDs in `SELF_VALIDATION_REPORT.md`. Verdict: **APPROVED WITH CONDITIONS to proceed to flagship demos; not a production-release sign-off**. Remaining conditions include physical-device mobile performance, assistive-technology accessibility review, HTMX 4 history-cache coverage, and external CI/independent review. The 20-swap stress check is complete locally.



## Completion record



Append dated entries here as each RM item is addressed. Implementation completion is distinct from release approval: the current pass has no open local RM implementation work, while remote CI and independent review remain release gates.



### 2026-12-17 - Self-validation gap closure pass (Workstreams 1-3)



- **Workstream 1 (`A-02`, `A-05`, `C-05`, `C-07`, `C-08`, `Q-14`)**: Added `Gsap.merge()` (deterministic merge + conflict `ValueError`), `trigger` (`load`/`hover`/`click`/`focus`/`in-view`) + `Gsap.on_hover()`/`on_click()`/`on_focus()`, `Gsap.quick_setter()` (`gsap.quickSetter()`), `FaststrapGsap.utils()`/`defaults()`, exhaustive numeric validation on `scroll_batch`/`draggable`/`observer`/`scroll_smoother`/`quick_setter`, and CDN/static-export unit coverage. Fixed `clearProps: undefined` bug on non-`from` GSAP tweens in `faststrap-gsap.js`.

- **Workstream 2 (`C-03`, `P-02`..`P-12`, `P-18`..`P-21`, `Q-02`, `Q-04`, `Q-08`..`Q-10`, `Q-13`, `R-07`)**: Added `tests/browser/test_gsap_gates.py` exercising real pinned GSAP 3.15.1 in Chromium for `random()`, `quickSetter`, `ScrollToPlugin`, `SplitText` + nested `<a>` + `aria-label`, `ScrambleTextPlugin`, `TextPlugin` XSS safety (`<img onerror>` rendered strictly as `textContent`), `DrawSVGPlugin`, `MorphSVGPlugin`, `MotionPathPlugin`, `CustomEase`/`CustomBounce`/`CustomWiggle`/`EasePack`, `Physics2DPlugin`/`PhysicsPropsPlugin`, `GSDevTools`/`MotionPathHelper`, gzipped payload budget (`< 58 KB`), emulated 375px Web Vitals (`LCP < 2500ms`, `CLS < 0.1`, click delay `< 200ms`), focus preservation, coalesced `ScrollTrigger.refresh()`, and a 20-swap `ScrollTrigger.getAll().length` leak stress test.

- **Workstream 3 (`Q-05`, `W-04`, `W-10`, `W-12`)**: Added pause/resume marquee (`DEMO-01`), `Observer` gesture gallery (`DEMO-09`), and `DrawSVG` + `MorphSVG` pair (`DEMO-10`).



### 2026-12-17 - Final verification gap closure



- Formatted the five browser test files flagged in the independent verification and expanded Q-10 listener counting to include the swap host and its descendant nodes. The metric remains subtree-scoped; it does not count document/window listeners.

- Added fail-closed behavior for browser gates and confirmed missing GSAP distribution fails collection when FASTSTRAP_REQUIRE_BROWSER=1.

- Reconciled the self-validation report's performance disposition and next actions. The flagship demo work remains open as planned; Q-09 physical-device metrics, assistive-technology review, R-06 history-cache coverage, remote CI, and listed recipe gaps remain separately identified.

- Final local checks: full suite **1,189 passed, 0 failed, 0 skipped**; browser matrix **25 passed**; Black, Ruff (including demos), mypy, strict MkDocs, JavaScript syntax, and git diff --check passed.



### 2026-12-17 - Flagship demonstration slice



- Implemented the gallery and first three flagship presentations described in `FLAGSHIP_DEMO_EXAMPLES_PLAN.md`: DEMO-01 product story, DEMO-06 live operations, and DEMO-13 timeline lab. The other eleven apps remain runnable, documented recipes.

- Fresh verification: `py -3.13 -m pytest tests/test_motion_demos.py -q --no-cov` -> **15 passed**; shared-environment `pytest tests/browser/test_motion_demos_render.py -m browser -q --no-cov` -> **15 passed** across all 14 apps plus gallery, three widths, reduced-motion, and JavaScript-disabled contexts.

- The functional test caught a stale case-sensitive timeline heading after the lab rewrite; the heading was corrected and the suite passed on rerun.

- Added a fresh Chromium interaction review for gallery and all three flagships. Product region swap updates to `eu-central-1`; operations warning filter returns the expected two rows and metric refresh updates KPI plus OOB toast; lab keyboard scrub advances progress, duration change updates Python source, and Copy source places `GsapTimeline` on the clipboard. No page errors occurred.

- Captured and visually reviewed current desktop/mobile screenshots in `output/playwright/`. Review exposed invisible DEMO-01 chapter content on mobile/reduced motion, absent timeline bar colors, excessive mobile stage height, and a mismatch between the nested beat position and displayed source/lane. Fixed these and recaptured. DEMO-01 chapters now render as a responsive three-card grid with content visible under reduced motion; the motion lab source and lane agree on the nested `intro+=duration*0.25` position.

- Final focused checks: motion demo Python suite **15 passed**; full gallery + fourteen app responsive/reduced-motion/no-JS browser matrix **15 passed**; Black, Ruff, and `git diff --check` passed. Optional chapter progress rail remains future polish. This is local demo verification, not remote CI or production-release approval.
