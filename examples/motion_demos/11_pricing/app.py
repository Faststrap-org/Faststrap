"""DEMO-11: Interactive SaaS Pricing & Comparison Page."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
    H1,
    Div,
    FastHTML,
    P,
    serve,
)  # noqa: I001 -- checkout path bootstrap intentionally splits imports

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir():
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Button,
    Container,
    Gsap,
    PricingGroup,
    PricingTier,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app, plugins=("Flip",))


@app.get("/")
def home():
    return Container(
        Div(
            H1("Transparent Pricing", cls="display-5 fw-bold", **Gsap.fade_up_attrs()),
            P("Switch between monthly and annual billing.", cls="lead text-muted mb-3"),
            Div(
                Button(
                    "Monthly",
                    variant="primary",
                    hx_get="/tiers?billing=monthly",
                    hx_target="#tiers",
                    hx_swap="outerHTML",
                ),
                Button(
                    "Annual (Save 20%)",
                    variant="outline-primary",
                    hx_get="/tiers?billing=annual",
                    hx_target="#tiers",
                    hx_swap="outerHTML",
                ),
                cls="d-flex gap-2 justify-content-center mb-4",
            ),
            cls="py-4 text-center",
        ),
        _tiers("monthly"),
    )


def _tiers(billing: str):
    pro_price = "$24" if billing == "annual" else "$29"
    ent_price = "$79" if billing == "annual" else "$99"
    return Div(
        PricingGroup(
            PricingTier("Starter", "$0", ["Core UI", "Zero-JS Fx"], cta_text="Start Free"),
            PricingTier(
                "Pro",
                pro_price,
                ["Full Motion", "HTMX Presets"],
                highlighted=True,
                cta_text="Choose Pro",
            ),
            PricingTier(
                "Enterprise", ent_price, ["Custom Themes", "Priority SLA"], cta_text="Contact Sales"
            ),
        ),
        id="tiers",
        **Gsap.pop_attrs(),
    )


@app.get("/tiers")
def tiers(billing: str = "monthly"):
    return _tiers(billing)


if __name__ == "__main__":
    serve()
