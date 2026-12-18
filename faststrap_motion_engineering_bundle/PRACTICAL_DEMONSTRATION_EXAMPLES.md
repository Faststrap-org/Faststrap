# Faststrap Motion — Practical Demonstration Applications



**Version:** 1.0

**Project:** Faststrap GSAP Integration

**Implementation stage:** Post-core integration deliverable (build only after the core integration passes its acceptance gates)

**Primary purpose:** Demonstrate what developers can actually build with Faststrap Motion.



---



## 1. Purpose



A framework animation integration should not be judged only by whether its functions work. Developers need to see what it enables them to create.



This document defines 14 practical, visually convincing demonstrations that Codex or Antigravity must build after the Faststrap Motion core implementation has been completed and validated. Each demonstration is a small, polished FastHTML/Faststrap application or independently runnable page using actual Faststrap Motion APIs.



## 2. General requirements



Every demonstration must:



1. Use FastHTML and Faststrap (`from faststrap import ...`).

2. Use the actual Faststrap Motion API (no fabricated API names).

3. Be responsive (`375px`, `768px`, `1280px`).

4. Have polished visual design (use custom CSS where appropriate; no React, Tailwind, or mandatory Node bundler).

5. Demonstrate specific GSAP capabilities.

6. Include a reduced-motion experience (`Q-01`).

7. Remain usable when JavaScript is disabled (`R-10`).

8. Avoid unnecessary decorative animation.

9. Include source code and running instructions.



## 3. Demonstration catalogue



### DEMO-01 — Premium SaaS Landing Page *(Essential)*

- **Objective:** Prove Faststrap Motion can power a modern, polished SaaS marketing site.

- **Required sections:** Navigation, Hero, Product preview, Feature grid, Statistics, Testimonials, Pricing, Final CTA, Footer.

- **Motion capabilities:** Hero entrance timeline, text reveal, staggered feature cards, scroll-triggered section reveals, product preview entrance, button hover interactions, subtle background movement.

- **Proves:** Timelines, stagger, entrance presets, ScrollTrigger, responsive animation.



### DEMO-02 — Creative Agency Portfolio *(Essential)*

- **Objective:** Demonstrate editorial-quality motion and sophisticated page transitions.

- **Required sections:** Full-screen hero, Selected projects, Agency introduction, Services, Client list, Contact.

- **Motion capabilities:** Large typography reveals, image reveal masks, staggered project cards, scroll-based transitions, hover image movement, coordinated timeline sequences.

- **Proves:** Advanced timelines, image reveals, stagger, custom effects, ScrollTrigger.



### DEMO-03 — Product Storytelling Website

- **Objective:** Demonstrate scroll-driven storytelling and controlled animation sequences.

- **Required sections:** Product introduction, Benefits, Feature explanations, Product comparison, Conversion CTA.

- **Motion capabilities:** Scroll-linked progress, pinned product section, sequential feature reveals, image/text sync, ScrollTrigger scrub, responsive fallback.

- **Proves:** ScrollTrigger, pinning, scrub, timeline coordination.



### DEMO-04 — Modern E-commerce Product Page

- **Objective:** Demonstrate motion in a conversion-focused interface.

- **Required sections:** Product gallery, Product info, Price & variants, Quantity controls, Add-to-cart interaction, Related products.

- **Motion capabilities:** Gallery transitions, image entrance, add-to-cart feedback, variant transition, related-product stagger, cart indicator animation.

- **Proves:** Interaction-based animation, reusable effects, component-level scoping.



### DEMO-05 — Editorial Magazine Website

- **Objective:** Demonstrate typography and image-heavy content presentation.

- **Required sections:** Editorial header, Featured story, Article grid, Category navigation, Article preview, Newsletter subscription.

- **Motion capabilities:** Headline line reveals, SplitText animation, image reveals, article card stagger, navigation transitions, responsive text re-splitting (`autoSplit`, `onSplit`).

- **Proves:** SplitText, `autoSplit`, `onSplit`, typography animation.



### DEMO-06 — Interactive Dashboard *(Essential)*

- **Objective:** Demonstrate subtle functional animation in a real application interface.

- **Required sections:** Sidebar, Header, KPI cards, Chart area, Activity feed, Recent transactions/records.

- **Motion capabilities:** Dashboard entrance sequence, KPI number transitions, card stagger, sidebar transitions, loading-state transitions, HTMX partial updates, toast notifications.

- **Proves:** Functional UI motion, HTMX lifecycle, scoped animations, reusable presets.



### DEMO-07 — Restaurant & Hospitality Website

- **Objective:** Demonstrate image-led presentation and premium brand storytelling.

- **Required sections:** Hero photography, Introduction, Menu highlights, Gallery, Reservations CTA, Location & contact.

- **Motion capabilities:** Hero image reveal, text entrance, gallery stagger, scroll-triggered image movement, hover interactions, menu transitions.

- **Proves:** Image reveals, timelines, ScrollTrigger, interaction effects.



### DEMO-08 — Real Estate Property Website

- **Objective:** Demonstrate a high-quality property discovery experience.

- **Required sections:** Property hero, Featured properties, Property details, Amenities, Gallery, Enquiry section.

- **Motion capabilities:** Property card reveals, gallery transitions, image parallax, staggered amenities, detail reveals, contact feedback.

- **Proves:** Reusable effects, scroll animation, image transitions.



### DEMO-09 — Photography Portfolio

- **Objective:** Demonstrate visual storytelling with minimal UI chrome.

- **Required sections:** Full-screen image intro, Selected photographs, Gallery, About, Contact.

- **Motion capabilities:** Full-screen image reveals, image transitions, scroll-based gallery sequences, hover image movement, text reveals, coordinated timelines.

- **Proves:** Image transitions, timelines, ScrollTrigger, advanced sequencing.



### DEMO-10 — Course & Education Landing Page

- **Objective:** Demonstrate an engaging educational product website.

- **Required sections:** Course hero, Learning outcomes, Curriculum, Instructor profile, Testimonials, Pricing, Enrolment CTA.

- **Motion capabilities:** Curriculum reveal, progress indicators, course-card stagger, section transitions, interactive FAQ, enrollment feedback.

- **Proves:** UI interaction animation, reusable presets, timeline sequencing.



### DEMO-11 — SaaS Pricing & Comparison Page

- **Objective:** Demonstrate interactive pricing and comparison components.

- **Required sections:** Pricing header, Billing selector, Pricing cards, Feature comparison, FAQ, CTA.

- **Motion capabilities:** Pricing value transitions, card emphasis, billing selector transitions, FAQ expand/collapse, comparison section reveals.

- **Proves:** Interactive state transitions, reusable component animations.



### DEMO-12 — HTMX-Powered Content Application *(Essential)*

- **Objective:** Prove Faststrap Motion handles real dynamic server-rendered interfaces.

- **Required functionality:** Section navigation, HTMX-loaded content, search, filtering, pagination, modal interaction, dynamic notifications.

- **Motion capabilities:** Enter/exit transitions, post-swap animation, OOB update animation, morph update handling, pre-removal cleanup, history navigation support.

- **Proves:** Core technical lifecycle — **must be tested under both HTMX 2 and HTMX 4**.



### DEMO-13 — Animated Timeline & Storytelling Showcase *(Essential)*

- **Objective:** Demonstrate the full timeline API independently of a conventional site.

- **Required sections:** Introduction, Sequential story panels, Timeline controls, Scroll-linked progress, Final summary.

- **Motion capabilities:** Multiple named timelines (`FaststrapGsap.get(id)`), labels, overlapping sequences, pause/resume, reverse, progress/seek controls, scrubbed timelines.

- **Proves:** Timelines are first-class and expressive.



### DEMO-14 — Motion Effects Playground

- **Objective:** Interactive showcase for exploring supported presets, tweens, stagger, timelines, ScrollTrigger, registered effects, quick interactions, and reduced-motion previews using the supported Faststrap Motion API.



## 4. Implementation priority



| Priority | Examples | Focus |

|---|---|---|

| First | `DEMO-01`, `DEMO-06`, `DEMO-12`, `DEMO-13` | Marketing motion, dashboard motion, HTMX 2/4 lifecycle, timelines |

| Second | `DEMO-02`, `DEMO-03`, `DEMO-04`, `DEMO-05` | Agency, scroll storytelling, e-commerce, SplitText editorial |

| Third | `DEMO-07`, `DEMO-08`, `DEMO-09`, `DEMO-10`, `DEMO-11` | Verticals & interactive pricing |

| Final | `DEMO-14` | Interactive playground |



## 5. Deliverable structure & acceptance



Adapt to Faststrap's existing `examples/` directory conventions (e.g. `examples/motion_demos/` with `README.md` + per-demo `app.py`, `styles.css`, `README.md`):



- All 14 demonstrations implemented using real FastHTML + Faststrap Motion APIs.

- Verified at `375px`, `768px`, and `1280px` with reduced-motion and JS-off checks.

- `DEMO-12` verified on both HTMX 2 and HTMX 4.

- Independently validated by Antigravity (`Gate E`).
