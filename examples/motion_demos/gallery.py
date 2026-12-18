"""Curated Faststrap Motion gallery: three flagships and fourteen runnable recipes."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H1, H2, Div, FastHTML, P, Span, Style, serve

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[2] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import Gsap, add_bootstrap, add_gsap  # noqa: E402

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app)

STYLES = """
:root{--ink:#18201d;--muted:#64716b;--paper:#f5f4ee;--line:#dfe3da;--purple:#6657d9}
body{background:var(--paper);color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,sans-serif}
.gallery-shell{max-width:1180px;margin:auto;padding:clamp(24px,6vw,76px) 22px}
.gallery-kicker{letter-spacing:.16em;text-transform:uppercase;font-size:.75rem;font-weight:800;color:#53645a}
.gallery-title{font-size:clamp(3rem,8vw,7.2rem);line-height:.94;letter-spacing:-.075em;max-width:900px;margin:20px 0}
.gallery-intro{font-size:1.12rem;max-width:660px;color:var(--muted);line-height:1.7}
.flagship-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:50px 0}
.flagship-card{min-height:280px;border-radius:24px;padding:25px;color:white;display:flex;flex-direction:column;justify-content:space-between}
.flagship-card:nth-child(1){background:#263e35}.flagship-card:nth-child(2){background:#16263a}.flagship-card:nth-child(3){background:#5549b4}
.flagship-number{font-size:.75rem;opacity:.72;letter-spacing:.12em}.flagship-card h2{font-size:1.8rem;letter-spacing:-.04em}.flagship-card p{opacity:.84;max-width:290px}.run-command{display:block;color:#e5eddf;font: .78rem ui-monospace,monospace;overflow-wrap:anywhere;border-top:1px solid #ffffff35;padding-top:13px}
.recipe-heading{border-top:1px solid var(--line);padding-top:25px;margin-top:52px}.recipe-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 30px}.recipe{display:flex;gap:18px;padding:18px 0;border-bottom:1px solid var(--line);color:inherit}.recipe-num{font-size:.8rem;color:var(--muted);padding-top:4px}.recipe-name{font-weight:750}.recipe-desc{font-size:.88rem;color:var(--muted);margin-top:4px}.recipe-command{font: .72rem ui-monospace,monospace;color:#53645a;margin-top:8px;overflow-wrap:anywhere}
@media(max-width:760px){.flagship-grid{grid-template-columns:1fr}.flagship-card{min-height:220px}.recipe-grid{grid-template-columns:1fr}}
"""

CATALOGUE = [
    (
        "01_saas_landing",
        "PulseCloud product story",
        "Editorial product narrative, accessible SplitText, workspace HTMX swap",
        "flagship",
    ),
    (
        "02_agency_portfolio",
        "Studio North portfolio",
        "Project reveals and coordinated timelines",
        "recipe",
    ),
    (
        "03_product_storytelling",
        "AcoustiCore product story",
        "Pinned scrubbed ScrollTrigger chapters",
        "recipe",
    ),
    ("04_ecommerce", "Chronos e-commerce", "Variant and cart state transitions", "recipe"),
    ("05_editorial", "Issue 42 editorial", "Responsive SplitText headlines", "recipe"),
    ("06_dashboard", "Northstar operations", "Real HTMX filters and metric refresh", "flagship"),
    ("07_restaurant", "Osteria Solare", "Image-led hospitality presentation", "recipe"),
    ("08_real_estate", "Architectural Homes", "Property discovery and reveals", "recipe"),
    ("09_photography", "Monochrome Studies", "Scroll-linked photography gallery", "recipe"),
    ("10_education", "Full-Stack Course", "Curriculum progress and SVG drawing", "recipe"),
    ("11_pricing", "SaaS Pricing", "Billing state transitions", "recipe"),
    ("12_htmx_content", "HTMX lifecycle", "Swap cleanup, OOB updates, and history", "recipe"),
    (
        "13_timeline_showcase",
        "Motion Lab",
        "Labeled beats, nesting, and timeline controls",
        "flagship",
    ),
    ("14_motion_playground", "Motion Playground", "Preset and timing explorer", "recipe"),
]


def _command(folder: str) -> str:
    return f"python examples/motion_demos/{folder}/app.py"


@app.get("/")
def home():
    featured = [item for item in CATALOGUE if item[3] == "flagship"]
    recipes = [item for item in CATALOGUE if item[3] == "recipe"]
    return Div(
        Style(STYLES),
        Div(
            Span("FASTSTRAP MOTION / FIELD GUIDE", cls="gallery-kicker"),
            H1("Python in.\nMotion out.", cls="gallery-title", style="white-space:pre-line"),
            P(
                "A showcase of server-rendered applications where animation supports the story, responds to real interface state, and respects the page lifecycle.",
                cls="gallery-intro",
            ),
            Div(
                *[
                    Div(
                        Span(f"FLAGSHIP / {folder[:2]}", cls="flagship-number"),
                        Div(H2(title), P(desc)),
                        Span(_command(folder), cls="run-command"),
                        cls="flagship-card",
                    )
                    for folder, title, desc, _ in featured
                ],
                cls="flagship-grid",
                **Gsap.scroll_batch(".flagship-card", preset="fade-up", stagger=0.08),
            ),
            H2("The recipe library", cls="recipe-heading"),
            P(
                "Fourteen independently runnable FastHTML + Faststrap examples. Copy the command from any entry and run it from the repository root.",
                cls="gallery-intro",
            ),
            Div(
                *[
                    Div(
                        Span(folder[:2], cls="recipe-num"),
                        Div(
                            Span(title, cls="recipe-name"),
                            Div(desc, cls="recipe-desc"),
                            Div(_command(folder), cls="recipe-command"),
                        ),
                        cls="recipe",
                    )
                    for folder, title, desc, _ in recipes
                ],
                cls="recipe-grid",
            ),
            cls="gallery-shell",
        ),
    )


if __name__ == "__main__":
    serve()
