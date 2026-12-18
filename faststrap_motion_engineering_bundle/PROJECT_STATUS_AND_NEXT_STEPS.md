# Faststrap Motion — Current Status and Next Steps



**Status date:** 2026-12-18

**This is the front page for Motion execution status.** The repository-root `ROADMAP.md` remains the source of truth for Faststrap's overall feature roadmap and identifies Motion as an unreleased v0.11.0 candidate. Older plans and reports remain as history/reference; they do not automatically authorize or start work.



## Where things stand



Faststrap has a substantial optional GSAP integration and a curated gallery with three flagship demos plus eleven runnable recipes. Locally recorded checks cover the implementation, real-browser lifecycle cases, the demo responsive/no-JavaScript matrix, and key flagship interactions.



This does **not** mean every GSAP API is wrapped, every plugin/use case is verified, or a pre-release is ready to publish. The active documentation and candidate-readiness plan records those boundaries and the current gated work. No publication is currently active.



## The one active work plan



[`GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md`](GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md) is now the active plan for deciding the candidate baseline, auditing the full Motion API, writing complete user/API documentation, closing evidence gaps, and preparing the v0.11.0 release decision package. It does not authorize publication.



The initial API/docs/example/evidence inventory is in [`GSAP_MOTION_API_COVERAGE_LEDGER.md`](GSAP_MOTION_API_COVERAGE_LEDGER.md). Treat its statuses as an initial audit, not a verification report; it deliberately distinguishes historical tracker results from current-baseline evidence.



The candidate docs cover overview, quick start, scroll and interaction recipes, timelines, plugins/assets, browser runtime, API reference, and migration. `mkdocs build --strict` passes and both generated LLM references have been refreshed; remaining per-plugin and assistive-technology evidence limits are tracked in the ledger.



The requested next line is v0.11.0 after the current v0.10.3 tag. Earlier direction favored a pre-release for real-world evaluation; because the API remains experimental and several external evidence gates are open, `v0.11.0a1` is the recommended first tag after Actions is green. No tag or publication has occurred. Keep capability expansion proposals in the backlog while this plan is active.



## Candidate verification on 2026-12-18



- Full local suite with required browser assets: **1,190 passed, 0 failed, 0 skipped** (9 existing warnings).

- Real-browser matrix: **26 passed** with GSAP 3.15.1, HTMX 2/4, and morphdom assets.

- `black --check src/faststrap tests`, `ruff check src/faststrap tests`, and `mypy src/faststrap --exclude 'src/faststrap/templates/.*'`: passed.

- `mkdocs build --strict`, JavaScript syntax check, and `git diff --check`: passed.

- Wheel and sdist build passed and contain `faststrap-gsap.js`. Since the next version tag is intentionally absent, Hatch derives a local `0.10.4.dev0` version from the current `v0.10.3` tag. The actual prerelease artifact version will be verified after the agreed `v0.11.0a1` tag step.

- GitHub Actions and independent checklist review remain pending. Physical-device Web Vitals, assistive-technology testing, HTMX 4 `history-cache`, and interactive GSDevTools/MotionPathHelper remain explicitly unverified.



## What is complete



- **Core remediation (`RM-01`…`RM-12`):** implementation work is recorded as complete locally in `REMEDIATION_TRACKER.md`. Remote CI and the independent checklist are release gates, not locally completed facts.

- **Flagship presentation:** gallery and DEMO-01, DEMO-06, DEMO-13 are implemented; the other eleven remain recipes. Current local demo checks and interaction evidence are in the tracker and flagship plan.

- **Capability comparison:** `CAPABILITY_ROADMAP_AND_PRERELEASE_PLAN.md` maps the planning list and defines future expansion. It is a proposal/backlog, not an approved implementation phase.



See the active plan for phased work and release gates. Do not copy old test counts into a new candidate report; results must be rerun against its exact commit. Do not start the physics-helper, horizontal-story, or additional recipe work unless the Phase 0 scope decision explicitly brings a specific item into this release.



## Feature overlap: how to keep the API coherent



Some apparent overlap is intentional and should remain layered:



- **Core `Fx` vs GSAP presets:** `Fx.slide_up` is a CSS keyframe with fixed token timing and no JavaScript runtime. A GSAP fade-up can look similar, but it supports configurable GSAP timing/vars, timeline composition, scroll triggers, plugins, and managed lifecycle. Treat them as alternatives for simple entrance motion; do not attach both to the same element for the same effect. Keep `Fx` as the default lightweight path.



- **Convenience helpers** (`Gsap.fade_up_attrs`, `Gsap.flip`, etc.) make common patterns discoverable.

- **Generic GSAP configuration** (`vars`, `to_vars`, `Step`) handles the broad property surface without one Python method per CSS property.

- **Browser escape hatch** (`FaststrapGsap.register`, `get`, `utils`, `defaults`) covers advanced or newly released GSAP APIs.



Before adding any new helper, require a concrete use case that generic vars or the escape hatch handle poorly, define its lifecycle/accessibility behavior, and add browser evidence. Do not add duplicate aliases for the same capability merely to make the API look larger.



## Document guide



| Document | Use it for | Status |

|---|---|---|

| `PROJECT_STATUS_AND_NEXT_STEPS.md` | Current status and active work plan | **Current authority** |

| `GSAP_MOTION_DOCS_AND_V011_RELEASE_PLAN.md` | Active full documentation and v0.11.0 candidate-readiness execution plan | **Active work plan** |

| `GSAP_MOTION_API_COVERAGE_LEDGER.md` | Source-to-doc-to-example-to-evidence inventory for every Motion export/plugin/runtime API | **Audit/evidence ledger; external and specified partials remain** |

| `docs/integrations/gsap.md` and `docs/integrations/gsap/` | Developer-facing GSAP Motion docs, from quick start to advanced reference | **Candidate docs present; strict build and repository tests passed** |

| Repository-root `ROADMAP.md` | Overall Faststrap shipped features, priorities, and framework roadmap | **Framework roadmap source of truth** |

| `REMEDIATION_TRACKER.md` | Evidence and local completion history for RM items; remote/independent gates | **Live evidence ledger** |

| `CAPABILITY_ROADMAP_AND_PRERELEASE_PLAN.md` | Capability map and future expansion ideas | **Proposed backlog; not active work** |

| `FASTSTRAP_MOTION_SPEC.md` | Intended architecture, contracts, and acceptance requirements | **Normative engineering reference; not proof of implementation** |

| `SELF_VALIDATION_REPORT.md` | Historical self-review snapshot and its limitations | **Historical; read with tracker/current report** |

| `FLAGSHIP_DEMO_EXAMPLES_PLAN.md` | Design rationale and completed flagship slice | **Completed locally** |

| `PRACTICAL_DEMONSTRATION_EXAMPLES.md` | Original fourteen-demo requirements | **Acceptance reference** |

| `AGENT_VALIDATION_CHECKLIST.md` | Independent reviewer checklist | **Pending independent sign-off** |

| `PHASE_0_READ_ONLY_AUDIT_PROMPT.md`, `CODING_AGENT_START_PROMPT.md` | Reusable agent prompts | **Reference templates; not current work orders** |



## Release boundary



The `v0.11.0a1` tag is recommended after GitHub Actions passes on the pushed candidate. No package has been published, and no remote CI or independent approval is claimed yet. Tagging/publishing waits for the user's confirmation that Actions is green.
