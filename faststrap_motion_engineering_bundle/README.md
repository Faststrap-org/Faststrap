# Faststrap Motion — Engineering Handoff



This bundle contains the engineering contract, audit history, demos, and roadmap for Faststrap Motion.



**Start here:** [`PROJECT_STATUS_AND_NEXT_STEPS.md`](PROJECT_STATUS_AND_NEXT_STEPS.md) is the current status authority. The other plans are references/history unless that page explicitly marks them active. The capability expansion roadmap is proposed backlog; it is not another active implementation plan.



## Package contents



| File | Purpose |

|---|---|

| `PROJECT_STATUS_AND_NEXT_STEPS.md` | **Start here** — current status, single next decision, and document guide |

| `FASTSTRAP_MOTION_SPEC.md` | **v2** — Merged product, architecture, CSP runtime, HTMX 2/4 lifecycle, API, plugin catalogue, acceptance IDs (`R-*`, `A-*`, `Q-*`, `T-*`), and release contract |

| `CAPABILITY_ROADMAP_AND_PRERELEASE_PLAN.md` | Capability-by-capability comparison with the planning list, sequenced expansion roadmap, pre-release claim guidance, and candidate release checklist |

| `PHASE_0_READ_ONLY_AUDIT_PROMPT.md` | Prompt for a repository-grounded audit before any edits |

| `CODING_AGENT_START_PROMPT.md` | Main kickoff prompt for the coding agent; enforces the phased workflow |

| `AGENT_VALIDATION_CHECKLIST.md` | Independent review checklist for Antigravity or a second coding agent |

| `PRACTICAL_DEMONSTRATION_EXAMPLES.md` | Post-integration catalogue of 14 production-style FastHTML + Faststrap Motion demo apps (`DEMO-01`..`DEMO-14`) |

| `REMEDIATION_TRACKER.md` | Live gap tracker for the independent review findings, fixes, acceptance evidence, and release gate |



## Project decision



The current priority is **GSAP maturity for premium production websites**. Freeze the existing Three.js integration at its current state. Do not expand Three.js, add another animation engine, or turn this project into a general simulation platform during this initiative.



The initiative name is **Faststrap Motion**.



## Required workflow



1. Give `PHASE_0_READ_ONLY_AUDIT_PROMPT.md` to Codex.

2. Codex inspects the actual repository and reports findings. It must not modify files in Phase 0.

3. Give the audit report and `FASTSTRAP_MOTION_SPEC.md` to Antigravity for an independent review. Antigravity should verify the report against the repository rather than merely agree with it.

4. Resolve disagreements and approve a realistic implementation plan.

5. Give `CODING_AGENT_START_PROMPT.md` and the approved plan to Codex to begin implementation in small phases.

6. After each phase, have Antigravity review the diff, tests, API compatibility, and browser behaviour.

7. Merge only after the relevant acceptance criteria pass.



## Important constraints



- Preserve existing public APIs unless a migration is explicitly approved.

- Do not invent current repository structure. Inspect it first.

- Do not implement the entire specification in one large change.

- Keep the integration optional and progressively enhanced.

- Python should be the primary developer experience; GSAP remains the browser runtime.

- Do not require React, Tailwind, shadcn, a Node build pipeline, or a bundler for ordinary Faststrap use.

- Load only the GSAP plugins actually requested by a page or component.

- Native browser scrolling remains the default. ScrollSmoother is optional.

- Reduced-motion preferences and lifecycle cleanup are release requirements, not later polish.



## Version and licensing notes



At the time this specification was prepared, the stable GSAP 3 line was preferred over the 4.0 beta. The repository audit must verify the current stable release and compatibility before changing the existing pinned version. Do not blindly upgrade dependencies.



GSAP's current standard license permits commercial use in websites, apps, and digital interfaces subject to its terms, while prohibiting competing visual, no-code animation-building tools. Support both CDN and self-hosted (`asset_base`) deployments, verify current redistribution/packaging terms before ever bundling GSAP assets in Faststrap's wheel, and do not classify ordinary educational content editors as prohibited without checking what they actually let users build. Always check official terms before release.



## Source references



- GSAP documentation: https://gsap.com/docs/v3/

- GSAP installation: https://gsap.com/docs/v3/Installation/

- GSAP plugins: https://gsap.com/docs/v3/Plugins/

- GSAP standard license: https://gsap.com/standard-license

- Faststrap repository: https://github.com/Faststrap-org/Faststrap

- Faststrap documentation: https://faststrap-org.github.io/Faststrap/



Treat official GSAP documentation and the actual Faststrap source as authoritative. This package is an engineering contract, not a claim that every listed capability already exists in Faststrap.
