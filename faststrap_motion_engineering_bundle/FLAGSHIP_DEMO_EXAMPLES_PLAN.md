# Faststrap Motion Flagship Demo Plan



**Status:** Flagship slice complete locally; see `PROJECT_STATUS_AND_NEXT_STEPS.md` for current project status and `REMEDIATION_TRACKER.md` for verification evidence. Release approval is separate.



## Why replace the current presentation



The 14 apps establish broad API coverage and now pass their functional/rendering gate. Reviewing their source shows why that is not yet a flagship showcase:



- Most pages use the same Bootstrap container/card composition and repeated `fade-up`, `pop`, or stagger reveals. The catalogue has capability breadth but little visual identity from one demo to the next.

- Several concepts are described more richly than they are shown. DEMO-09 labels blank text panels as photographic plates instead of presenting imagery; DEMO-08 property cards and DEMO-07 restaurant sections likewise lack authored visual assets and a clear scene composition.

- Motion is often decorative entrance animation. The page rarely teaches the viewer what the motion is doing, how the server-rendered state changes, or what Faststrap's lifecycle handles.

- DEMO-13 is an API control panel: its play/pause/reverse buttons sit above three generic cards, with little timeline visualization or explanation of labels, positions, nesting, and state.

- DEMO-14 collects a couple of form inputs and a preview button, but does not expose enough controls or a before/after comparison to teach motion design.

- The pages are independent runnable files. That is useful for copying, but there is no curated gallery entry point or visual system that makes the whole set feel like a product-quality showcase.



These are visual and instructional shortcomings, separate from RM-09's now-passing render, responsiveness, reduced-motion, and JavaScript-off checks.



## Recommendation



Build **three authored flagship applications** first, then retain the remaining examples as focused API recipes and link them from a gallery index. Keep the implementation FastHTML + Faststrap + external GSAP only: no mandatory frontend bundler or second animation library. Use original CSS-built scenes and small local SVG assets where needed so the showcase is deterministic, offline-friendly, licensable, and easy to run.



### 1. Product story: “From request to live workspace”



Turn DEMO-01/03 into one crafted SaaS product narrative. A strong opening composition introduces a believable product interface; scrolling reveals three editorial chapters, with a pinned progress rail and carefully paced transitions. A real HTMX action updates a server-rendered workspace panel and demonstrates replacement without replaying unrelated page motion. End with a real pricing/action section.



Show: sequenced timeline and labels, split typography with accessible source text, ScrollTrigger, reduced-motion alternative, and one purposeful HTMX replacement. Give each scene a clear start/end state; no perpetual decorative movement.



### 2. Live operations: “A dashboard that changes safely”



Rebuild DEMO-06 around an intentional operations story: KPI cards, a small SVG trend graphic, activity stream, and filterable server-rendered event rows. “Refresh” and filters return real HTMX fragments; updates animate only changed content and retain keyboard/focus context. A compact motion inspector explains which region owns each animation and provides reduced-motion and pause controls.



Show: FastHTML partial responses, OOB toast, append and replacement, scoped lifecycle cleanup/remount, `GsapReveal`, stagger, responsive data layout, and credible loading/empty/error states. Use deterministic sample data and label it as such.



### 3. Motion lab: “Understand the timeline”



Replace DEMO-13/14's disconnected controls with a split view: a large stage containing three meaningful objects/scenes and a synchronized timeline lane with labeled beats, nested sequence, scrubber, duration/ease controls, and play/pause/reverse/restart. Show the corresponding Faststrap Python snippet beside the preview, with copyable source and a reset path. Add an explicit reduced-motion state and safe bounds for user-selected values.



Show: timeline labels/position parameters/nesting and controls, presets and custom vars, keyboard-operable controls, animation state inspection, and an honest mapping from the Python declaration to the visible result.



## Shared gallery and design direction



- Add a gallery index that introduces the three flagships and links to all 14 focused recipes. Each entry states the visual goal, APIs demonstrated, requirements, and run command.

- Give each flagship a distinct art direction: product story uses warm editorial typography and a luminous interface mockup; operations uses a restrained dark control-room palette with clear data hierarchy; motion lab uses a bright paper/canvas workspace with timeline markings. Reuse navigation, spacing, focus, reduced-motion, and code-panel patterns without making all three look alike.

- Author small SVG/HTML visuals in-repo. Avoid remote image/CDN dependencies beyond GSAP assets already required by the integration. Provide `alt`/accessible labels and useful fallbacks.

- Keep content visible in initial HTML. Motion enhances visible sections only after the runtime and requested plugins are ready; no hidden-on-load text. Honor reduced motion at startup and when the preference changes.

- Make every demo's primary action meaningful and server-backed where the example claims HTMX behavior. Keep forms/buttons keyboard usable, show focus, announce status updates, and preserve focus after swaps.



## Delivery sequence



1. Create a short visual specification and rough desktop/mobile wireframes for the gallery and three flagship scenes; agree on content, colors, type, and local illustration approach.

2. Build the gallery shell and shared accessible primitives, then implement the product story as the visual-quality benchmark.

3. Implement the operations dashboard with real HTMX states and lifecycle behavior.

4. Implement the interactive motion lab and source-to-preview explanation.

5. Update the catalogue/README and add route-level browser checks for each primary interaction, three viewport widths, reduced motion, JavaScript disabled, focus, console errors, and no overflow.



## Acceptance criteria



- A first-time viewer can explain the use case and the motion purpose after one short interaction; the visual is not just a grid of cards with entrance effects.

- All three flagships have distinct composition, real content density, finished empty/error/success states where applicable, and mobile layouts designed at 375, 768, and 1280 CSS pixels.

- Motion is tied to narrative or state change, remains bounded, avoids scroll hijacking, cleans up across HTMX swaps, and does not replay unrelated elements.

- No-JavaScript and reduced-motion versions preserve complete content and useful interaction paths; no element is hidden pending GSAP.

- Browser checks verify key interactions and focus behavior, not only HTTP status and overflow. Screenshots are reviewed at the three required viewport sizes before calling the presentation complete.

- All samples run from the documented checkout with the same public Faststrap APIs and remain copyable without a build step.



## Scope boundary



## Implementation progress - 2026-12-17



- Added a curated gallery in `examples/motion_demos/gallery.py` with three flagship descriptions, the complete fourteen-recipe index, and repository-root run commands.

- Reworked DEMO-01 into a warm editorial product story with a local SVG workspace, functional HTMX region swap, corrected pricing API usage, visible no-JS content, and an explicit section progression.

- Reworked DEMO-06 into a distinct operations console with searchable/filterable deterministic events, scoped KPI refresh, OOB toast, empty state, and a motion-ownership/reduced-motion inspector.

- Reworked DEMO-13 into a timeline lab with meaningful scene beats, labels and nesting, keyboard-operable playback and progress controls, safe duration/ease configuration through a server-rendered fragment, and a copyable Python declaration.

- Added/updated per-app instructions and the catalogue README. The other eleven demonstrations remain focused recipes as intended by the recommendation.

- Local evidence: all 14 apps plus gallery pass responsive/no-JS/reduced-motion checks at 375/768/1280 (`tests/browser/test_motion_demos_render.py`, **15 passed**); motion-demo API tests **15 passed**; manually exercised product HTMX swap, dashboard filter/refresh, and lab scrub/config interactions in Chromium without page errors. Screenshots are in `output/playwright/` for visual review.



Flagship implementation and local verification are complete for this pass. A pinned chapter progress indicator for DEMO-01 is optional backlog, not a blocker. This local work is not an independent production-release sign-off.



RM-09 remains functionally closed; this work improves the follow-up presentation. Do not expand Three.js or add another frontend framework as part of this plan.
