# Faststrap Motion — Practical Demonstration Applications

Fourteen runnable FastHTML + Faststrap Motion demonstrations covering marketing sites, editorial typography, scroll-driven storytelling, interactive dashboards, HTMX 2/4 lifecycle, and timeline controls. Three are curated flagship experiences; the other eleven remain focused recipes.

## Start with the flagship gallery

Run the curated index from the repository root:

```bash
python examples/motion_demos/gallery.py
```

The gallery describes the visual goal and Faststrap Motion behavior for each app and prints its run command. The flagship apps have distinct visual systems:

- **DEMO-01, Product story:** warm editorial framing, an authored workspace illustration, a server-rendered region switch, and section-led motion.
- **DEMO-06, Live operations:** a restrained control-room dashboard with searchable/filterable sample events, HTMX metric refresh, and an out-of-band status toast.
- **DEMO-13, Motion lab:** a paper-like timeline workspace that explains labels, overlaps, nesting, and play/pause/reverse/seek controls next to the Python declaration.

Each app also has a local `README.md` with its focused run notes.

## Running Any Demo

From the Faststrap repository root, install the checkout's dependencies and run a demo:

```bash
python -m pip install -e .
```

```bash
python examples/motion_demos/01_saas_landing/app.py
```

Or with Uvicorn:

```bash
uvicorn examples.motion_demos.01_saas_landing.app:app --reload
```

Each demo puts this checkout's `src/` directory first on `sys.path` before importing Faststrap. This avoids accidentally loading an older globally installed Faststrap that does not export the Motion API, including `GsapTimeline`.

All demos use real Faststrap + Faststrap Motion APIs (`add_gsap`, `Gsap`, `GsapReveal`, `GsapTimeline`, `Step`, `Label`, `Scroll`), remain usable with JavaScript disabled, and respect `prefers-reduced-motion`.

## Catalogue

| Demo | Directory | Capabilities Demonstrated |
|---|---|---|
| **DEMO-01** | `01_saas_landing/` | Hero `GsapTimeline`, `Gsap.split_attrs`, `Gsap.scroll_batch`, `Gsap.on_scroll`, `Gsap.magnetic` |
| **DEMO-02** | `02_agency_portfolio/` | Coordinated `GsapTimeline`, `Label`, `NestedTimeline`, staggered project grid, `Gsap.on_scroll` |
| **DEMO-03** | `03_product_storytelling/` | Pinned scrubbed `GsapTimeline(..., scroll=Scroll(pin=True, scrub=1))`, `Gsap.scroll_to` |
| **DEMO-04** | `04_ecommerce/` | `Gsap.flip`, interactive variant/cart HTMX swaps, `Gsap.magnetic`, `Gsap.pop_attrs` |
| **DEMO-05** | `05_editorial/` | `Gsap.split_attrs(..., auto_split=True)`, `Gsap.on_scroll`, `Gsap.scroll_batch` |
| **DEMO-06** | `06_dashboard/` | Dashboard entrance sequence, HTMX partial updates, `ModernToast`, `Gsap.stagger_attrs` |
| **DEMO-07** | `07_restaurant/` | Hero timeline, gallery `Gsap.scroll_batch`, `Gsap.on_scroll`, `Gsap.scroll_to` |
| **DEMO-08** | `08_real_estate/` | Property card `Gsap.scroll_batch`, detail reveals, `Gsap.flip`, `Gsap.on_scroll` |
| **DEMO-09** | `09_photography/` | Full-screen image reveals, `GsapTimeline`, horizontal/scroll-linked gallery (`Scroll`) |
| **DEMO-10** | `10_education/` | Curriculum `Gsap.scroll_batch`, progress `Gsap.draw_svg`, FAQ & enrollment feedback |
| **DEMO-11** | `11_pricing/` | Interactive billing toggle (HTMX), `Gsap.flip`, `Gsap.pop_attrs`, FAQ reveals |
| **DEMO-12** | `12_htmx_content/` | HTMX 2/4 `outerHTML`, `beforeend` append, OOB swaps, `Gsap.flip`, pre-removal cleanup |
| **DEMO-13** | `13_timeline_showcase/` | Named `GsapTimeline`, `Label`, `NestedTimeline`, `Gsap.control_attrs` (`play`/`pause`/`reverse`/`restart`) |
| **DEMO-14** | `14_motion_playground/` | Interactive preset/duration/delay/ease/stagger explorer using Faststrap Motion APIs |
